"""Service 1: Authentication & User Management (Port 8001).

Handles registration, login, logout audit, JWT issuance, RBAC, profile,
and admin user management backed by PostgreSQL.
"""
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session

from common.audit import write_audit_log
from common.config import get_settings
from common.database import get_db, init_db
from common.metrics import attach_prometheus_metrics
from common.models import AuditLog, Role, User
from common.security import (
    create_access_token,
    get_current_token_payload,
    hash_password,
    require_roles,
    verify_password,
)

settings = get_settings()
app = FastAPI(title="CloudBlitz Auth & User Service", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
attach_prometheus_metrics(app, "auth-service")


@app.on_event("startup")
def on_startup() -> None:
    init_db()


class RegisterRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=150)
    password: str = Field(min_length=6, max_length=128)
    role: str = Field(default="viewer")


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class ProfileUpdateRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=150)


class UserRoleUpdateRequest(BaseModel):
    role: str
    is_active: bool = True


def _ensure_role(db: Session, role_name: str) -> Role:
    name = role_name.lower()
    if name not in {"admin", "engineer", "viewer"}:
        name = "viewer"
    role = db.query(Role).filter(Role.name == name).first()
    if not role:
        role = Role(name=name, description=f"{name.title()} role")
        db.add(role)
        db.commit()
        db.refresh(role)
    return role


def _serialize_user(user: User) -> dict:
    return {
        "id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "role": user.role.name if user.role else "viewer",
        "is_active": user.is_active,
        "created_at": user.created_at.isoformat() if user.created_at else None,
    }


@app.get("/health")
def health():
    return {"service": "auth-service", "status": "ok"}


@app.post("/auth/register", status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email.lower()).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email is already registered.")
    # Prevent self-escalation to admin on public registration
    requested_role = "viewer" if payload.role.lower() == "admin" else payload.role.lower()
    role = _ensure_role(db, requested_role)
    user = User(
        email=payload.email.lower(),
        full_name=payload.full_name.strip(),
        password_hash=hash_password(payload.password),
        role_id=role.id,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    write_audit_log(db, "auth-service", "USER_REGISTERED", user.id, "user", user.id, f"Registered {user.email}")
    token = create_access_token(subject=str(user.id), role=role.name, full_name=user.full_name)
    return {"access_token": token, "token_type": "bearer", "user": _serialize_user(user)}


@app.post("/auth/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower()).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is disabled.")
    role_name = user.role.name if user.role else "viewer"
    token = create_access_token(subject=str(user.id), role=role_name, full_name=user.full_name)
    write_audit_log(db, "auth-service", "USER_LOGIN", user.id, "user", user.id, "JWT issued")
    return {"access_token": token, "token_type": "bearer", "user": _serialize_user(user)}


@app.post("/auth/logout")
def logout(
    token_payload: dict = Depends(get_current_token_payload),
    db: Session = Depends(get_db),
):
    user_id = int(token_payload.get("sub", 0)) or None
    write_audit_log(db, "auth-service", "USER_LOGOUT", user_id, "user", user_id, "Session ended")
    return {"message": "Logged out successfully."}


@app.get("/auth/me")
def get_me(
    token_payload: dict = Depends(get_current_token_payload),
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.id == int(token_payload["sub"])).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")
    return _serialize_user(user)


@app.put("/auth/me")
def update_me(
    body: ProfileUpdateRequest,
    token_payload: dict = Depends(get_current_token_payload),
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.id == int(token_payload["sub"])).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")
    user.full_name = body.full_name.strip()
    db.commit()
    db.refresh(user)
    write_audit_log(db, "auth-service", "PROFILE_UPDATED", user.id, "user", user.id)
    return _serialize_user(user)


@app.get("/users")
def list_users(
    _payload: dict = Depends(require_roles("admin", "engineer")),
    db: Session = Depends(get_db),
):
    users = db.query(User).order_by(User.id.asc()).all()
    return {"items": [_serialize_user(u) for u in users], "total": len(users)}


@app.put("/users/{user_id}")
def update_user_role(
    user_id: int,
    body: UserRoleUpdateRequest,
    admin_payload: dict = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")
    role = _ensure_role(db, body.role)
    user.role_id = role.id
    user.is_active = body.is_active
    db.commit()
    db.refresh(user)
    write_audit_log(
        db,
        "auth-service",
        "USER_ROLE_UPDATED",
        int(admin_payload["sub"]),
        "user",
        user.id,
        f"role={role.name}, active={body.is_active}",
    )
    return _serialize_user(user)


@app.get("/audit-logs")
def list_audit_logs(
    limit: int = 50,
    _payload: dict = Depends(require_roles("admin", "engineer")),
    db: Session = Depends(get_db),
):
    logs = (
        db.query(AuditLog)
        .order_by(AuditLog.created_at.desc())
        .limit(min(limit, 200))
        .all()
    )
    return {
        "items": [
            {
                "id": log.id,
                "user_id": log.user_id,
                "service_name": log.service_name,
                "action": log.action,
                "entity_type": log.entity_type,
                "entity_id": log.entity_id,
                "details": log.details,
                "created_at": log.created_at.isoformat(),
            }
            for log in logs
        ]
    }
