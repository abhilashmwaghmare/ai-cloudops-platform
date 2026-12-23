"""Service 6: Reporting & Analytics (Port 8006).

Generates daily and monthly CloudOps reports, stores report metadata in PostgreSQL,
and streams CSV exports with resource, utilization, and estimated cost breakdowns.
"""
import csv
from datetime import date, datetime, timezone
import io
import json

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from sqlalchemy import desc
from sqlalchemy.orm import Session

from common.audit import write_audit_log
from common.config import get_settings
from common.database import get_db, init_db
from common.metrics import attach_prometheus_metrics
from common.models import AIRecommendation, Alert, CloudResource, CostRecord, Report, ResourceMetric
from common.pricing import estimate_monthly_cost
from common.security import get_current_token_payload, require_roles

settings = get_settings()
app = FastAPI(title="CloudBlitz Reporting & Analytics Service", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
attach_prometheus_metrics(app, "reporting-service")


@app.on_event("startup")
def on_startup() -> None:
    init_db()


class ReportGenerateRequest(BaseModel):
    report_type: str = Field(default="monthly", pattern="^(daily|monthly|cost_summary)$")
    title: str = Field(default="", max_length=200)


def _compute_snapshot(db: Session) -> dict:
    resources = db.query(CloudResource).all()
    total_cost = 0.0
    cpus, mems = [], []
    rows = []
    for r in resources:
        m = (
            db.query(ResourceMetric)
            .filter(ResourceMetric.resource_id == r.id)
            .order_by(desc(ResourceMetric.recorded_at))
            .first()
        )
        c = (
            db.query(CostRecord)
            .filter(CostRecord.resource_id == r.id)
            .order_by(desc(CostRecord.period_start))
            .first()
        )
        monthly = c.estimated_monthly_cost if c else estimate_monthly_cost(r.instance_type)
        total_cost += monthly
        if m and r.status == "running":
            cpus.append(m.cpu_utilization)
            mems.append(m.memory_utilization)
        rows.append({
            "resource_uid": r.resource_uid,
            "name": r.name,
            "type": r.resource_type,
            "region": r.region,
            "instance_type": r.instance_type or "",
            "environment": r.environment,
            "status": r.status,
            "cpu_utilization": m.cpu_utilization if m else 0.0,
            "memory_utilization": m.memory_utilization if m else 0.0,
            "disk_utilization": m.disk_utilization if m else 0.0,
            "estimated_monthly_cost_usd": monthly,
        })

    open_recs = db.query(AIRecommendation).filter(AIRecommendation.status == "open").all()
    potential_savings = round(sum(r.estimated_monthly_savings for r in open_recs), 2)
    active_alerts = db.query(Alert).filter(Alert.status == "active").count()

    return {
        "total_resources": len(resources),
        "total_estimated_monthly_cost_usd": round(total_cost, 2),
        "potential_monthly_savings_usd": potential_savings,
        "avg_cpu_utilization": round(sum(cpus) / len(cpus), 2) if cpus else 0.0,
        "avg_memory_utilization": round(sum(mems) / len(mems), 2) if mems else 0.0,
        "active_alerts": active_alerts,
        "open_recommendations": len(open_recs),
        "note": "Costs are estimated from configurable pricing catalog (not live AWS billing).",
        "resources": rows,
    }


@app.get("/health")
def health():
    return {"service": "reporting-service", "status": "ok"}


@app.get("/reports")
def list_reports(
    _payload: dict = Depends(get_current_token_payload),
    db: Session = Depends(get_db),
):
    reports = db.query(Report).order_by(desc(Report.created_at)).all()
    return {
        "items": [
            {
                "id": r.id,
                "report_type": r.report_type,
                "title": r.title,
                "period_start": r.period_start.isoformat(),
                "period_end": r.period_end.isoformat(),
                "summary": json.loads(r.summary_json) if r.summary_json else {},
                "created_at": r.created_at.isoformat(),
            }
            for r in reports
        ]
    }


@app.post("/reports/generate", status_code=201)
def generate_report(
    body: ReportGenerateRequest,
    token_payload: dict = Depends(require_roles("admin", "engineer")),
    db: Session = Depends(get_db),
):
    today = date.today()
    period_start = today if body.report_type == "daily" else today.replace(day=1)
    title = body.title.strip() or f"{body.report_type.replace('_', ' ').title()} Report - {today.isoformat()}"
    snap = _compute_snapshot(db)
    summary_only = {k: v for k, v in snap.items() if k != "resources"}

    report = Report(
        created_by=int(token_payload["sub"]),
        report_type=body.report_type,
        title=title,
        period_start=period_start,
        period_end=today,
        summary_json=json.dumps(summary_only),
        created_at=datetime.now(timezone.utc).replace(tzinfo=None),
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    write_audit_log(
        db, "reporting-service", "REPORT_GENERATED", int(token_payload["sub"]), "report", report.id, title
    )
    return {
        "id": report.id,
        "report_type": report.report_type,
        "title": report.title,
        "period_start": report.period_start.isoformat(),
        "period_end": report.period_end.isoformat(),
        "summary": summary_only,
        "created_at": report.created_at.isoformat(),
    }


@app.get("/reports/export/csv")
def export_csv(
    _payload: dict = Depends(get_current_token_payload),
    db: Session = Depends(get_db),
):
    snap = _compute_snapshot(db)
    output = io.StringIO()
    fieldnames = [
        "resource_uid",
        "name",
        "type",
        "region",
        "instance_type",
        "environment",
        "status",
        "cpu_utilization",
        "memory_utilization",
        "disk_utilization",
        "estimated_monthly_cost_usd",
    ]
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()
    for row in snap["resources"]:
        writer.writerow(row)
    output.seek(0)
    filename = f"cloudblitz_cloudops_report_{date.today().isoformat()}.csv"
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@app.get("/reports/{report_id}")
def get_report(
    report_id: int,
    _payload: dict = Depends(get_current_token_payload),
    db: Session = Depends(get_db),
):
    r = db.query(Report).filter(Report.id == report_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Report not found.")
    return {
        "id": r.id,
        "report_type": r.report_type,
        "title": r.title,
        "period_start": r.period_start.isoformat(),
        "period_end": r.period_end.isoformat(),
        "summary": json.loads(r.summary_json) if r.summary_json else {},
        "created_at": r.created_at.isoformat(),
    }
