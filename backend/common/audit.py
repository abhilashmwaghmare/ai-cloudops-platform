"""Audit log helper usable from any microservice."""
from sqlalchemy.orm import Session
from common.models import AuditLog


def write_audit_log(
    db: Session,
    service_name: str,
    action: str,
    user_id: int | None = None,
    entity_type: str | None = None,
    entity_id: str | None = None,
    details: str | None = None,
) -> None:
    entry = AuditLog(
        user_id=user_id,
        service_name=service_name,
        action=action,
        entity_type=entity_type,
        entity_id=str(entity_id) if entity_id is not None else None,
        details=details,
    )
    db.add(entry)
    db.commit()
