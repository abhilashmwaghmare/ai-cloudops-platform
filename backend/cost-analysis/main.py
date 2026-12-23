"""Service 3: Cost Analysis & Optimization (Port 8003).

Calculates estimated monthly expenditures using a configurable pricing catalog,
detects idle/underutilized resources, generates rightsizing opportunities, and
tracks optimization history in PostgreSQL.
"""
from collections import defaultdict
from datetime import datetime, timezone

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import desc
from sqlalchemy.orm import Session

from common.audit import write_audit_log
from common.config import get_settings
from common.database import get_db, init_db
from common.metrics import attach_prometheus_metrics
from common.models import CloudResource, CostRecord, OptimizationHistory, ResourceMetric
from common.pricing import estimate_monthly_cost, suggest_downsize
from common.security import get_current_token_payload, require_roles

settings = get_settings()
app = FastAPI(title="CloudBlitz Cost Analysis & Optimization Service", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
attach_prometheus_metrics(app, "cost-analysis")


@app.on_event("startup")
def on_startup() -> None:
    init_db()


class RecordOptimizationRequest(BaseModel):
    resource_id: int
    action_taken: str = Field(min_length=3, max_length=255)
    after_monthly_cost: float = Field(ge=0.0)
    status: str = Field(
        default="simulated_applied",
        pattern="^(proposed|approved|simulated_applied|dismissed)$",
    )


@app.get("/health")
def health():
    return {"service": "cost-analysis", "status": "ok"}


@app.get("/costs/summary")
def cost_summary(
    _payload: dict = Depends(get_current_token_payload),
    db: Session = Depends(get_db),
):
    resources = db.query(CloudResource).all()
    total_monthly = 0.0
    potential_savings = 0.0
    idle_resources = []
    by_env: dict[str, float] = defaultdict(float)
    by_type: dict[str, float] = defaultdict(float)

    for res in resources:
        latest_cost = (
            db.query(CostRecord)
            .filter(CostRecord.resource_id == res.id)
            .order_by(desc(CostRecord.period_start))
            .first()
        )
        monthly = latest_cost.estimated_monthly_cost if latest_cost else estimate_monthly_cost(res.instance_type)
        total_monthly += monthly
        by_env[res.environment] += monthly
        by_type[res.resource_type] += monthly

        latest_metric = (
            db.query(ResourceMetric)
            .filter(ResourceMetric.resource_id == res.id)
            .order_by(desc(ResourceMetric.recorded_at))
            .first()
        )
        cpu = latest_metric.cpu_utilization if latest_metric else 0.0
        target, savings = suggest_downsize(res.instance_type)

        if res.status == "available":
            savings = round(monthly * 0.5, 2)
            potential_savings += savings
            idle_resources.append({
                "id": res.id,
                "name": res.name,
                "resource_type": res.resource_type,
                "instance_type": res.instance_type,
                "cpu_utilization": cpu,
                "estimated_monthly_cost": monthly,
                "potential_monthly_savings": savings,
                "suggestion": "Unattached storage volume — snapshot and review deletion",
            })
        elif res.status == "running" and cpu < settings.IDLE_CPU_THRESHOLD:
            potential_savings += savings
            idle_resources.append({
                "id": res.id,
                "name": res.name,
                "resource_type": res.resource_type,
                "instance_type": res.instance_type,
                "cpu_utilization": cpu,
                "estimated_monthly_cost": monthly,
                "potential_monthly_savings": savings,
                "suggestion": f"Rightsize to {target}" if target else "Schedule non-prod stop/start",
            })

    return {
        "currency": "USD",
        "disclaimer": "Estimated costs computed from configurable on-demand pricing catalog — NOT live AWS billing.",
        "total_estimated_monthly_cost": round(total_monthly, 2),
        "potential_monthly_savings": round(potential_savings, 2),
        "optimized_monthly_cost": round(max(0.0, total_monthly - potential_savings), 2),
        "idle_resource_count": len(idle_resources),
        "idle_resources": idle_resources,
        "by_environment": [{"environment": k, "cost": round(v, 2)} for k, v in by_env.items()],
        "by_resource_type": [{"resource_type": k, "cost": round(v, 2)} for k, v in by_type.items()],
    }


@app.get("/costs/trends")
def cost_trends(
    _payload: dict = Depends(get_current_token_payload),
    db: Session = Depends(get_db),
):
    records = db.query(CostRecord).order_by(CostRecord.period_start.asc()).all()
    monthly_totals: dict[str, float] = defaultdict(float)
    for rec in records:
        label = rec.period_start.strftime("%Y-%m")
        monthly_totals[label] += rec.estimated_monthly_cost
    return {
        "currency": "USD",
        "note": "Historical estimated monthly cost series (demo pricing catalog).",
        "items": [{"month": k, "estimated_cost": round(v, 2)} for k, v in sorted(monthly_totals.items())],
    }


@app.get("/costs/records")
def list_cost_records(
    limit: int = 100,
    _payload: dict = Depends(get_current_token_payload),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(CostRecord, CloudResource.name, CloudResource.instance_type, CloudResource.resource_type)
        .join(CloudResource, CloudResource.id == CostRecord.resource_id)
        .order_by(desc(CostRecord.period_start))
        .limit(min(limit, 300))
        .all()
    )
    return {
        "items": [
            {
                "id": rec.id,
                "resource_id": rec.resource_id,
                "resource_name": rname,
                "instance_type": itype,
                "resource_type": rtype,
                "period_start": rec.period_start.isoformat(),
                "period_end": rec.period_end.isoformat(),
                "estimated_monthly_cost": rec.estimated_monthly_cost,
                "hourly_rate": rec.hourly_rate,
                "currency": rec.currency,
                "source_note": rec.source_note,
            }
            for rec, rname, itype, rtype in rows
        ]
    }


@app.get("/costs/history")
def list_optimization_history(
    _payload: dict = Depends(get_current_token_payload),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(OptimizationHistory, CloudResource.name)
        .join(CloudResource, CloudResource.id == OptimizationHistory.resource_id)
        .order_by(desc(OptimizationHistory.executed_at))
        .all()
    )
    return {
        "items": [
            {
                "id": h.id,
                "resource_id": h.resource_id,
                "resource_name": rname,
                "action_taken": h.action_taken,
                "before_monthly_cost": h.before_monthly_cost,
                "after_monthly_cost": h.after_monthly_cost,
                "monthly_savings": h.monthly_savings,
                "status": h.status,
                "executed_at": h.executed_at.isoformat(),
            }
            for h, rname in rows
        ]
    }


@app.post("/costs/optimize/record", status_code=201)
def record_optimization(
    body: RecordOptimizationRequest,
    token_payload: dict = Depends(require_roles("admin", "engineer")),
    db: Session = Depends(get_db),
):
    res = db.query(CloudResource).filter(CloudResource.id == body.resource_id).first()
    if not res:
        raise HTTPException(status_code=404, detail="Resource not found.")
    latest_cost = (
        db.query(CostRecord)
        .filter(CostRecord.resource_id == res.id)
        .order_by(desc(CostRecord.period_start))
        .first()
    )
    before_cost = latest_cost.estimated_monthly_cost if latest_cost else estimate_monthly_cost(res.instance_type)
    savings = round(max(0.0, before_cost - body.after_monthly_cost), 2)
    entry = OptimizationHistory(
        resource_id=res.id,
        approved_by=int(token_payload["sub"]),
        action_taken=body.action_taken,
        before_monthly_cost=before_cost,
        after_monthly_cost=body.after_monthly_cost,
        monthly_savings=savings,
        status=body.status,
        executed_at=datetime.now(timezone.utc).replace(tzinfo=None),
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    write_audit_log(
        db, "cost-analysis", "OPTIMIZATION_RECORDED", int(token_payload["sub"]), "optimization_history", entry.id, body.action_taken
    )
    return {"id": entry.id, "monthly_savings": entry.monthly_savings, "status": entry.status}
