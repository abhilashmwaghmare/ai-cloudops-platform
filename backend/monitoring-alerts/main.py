"""Service 5: Monitoring & Alert Management (Port 8005).

Evaluates CPU, memory, and disk thresholds, detects abnormal patterns,
manages incident lifecycle (active -> acknowledged -> resolved), and exposes
Prometheus metrics for Grafana dashboards.
"""
from datetime import datetime, timezone
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import desc
from sqlalchemy.orm import Session

from common.audit import write_audit_log
from common.config import get_settings
from common.database import get_db, init_db
from common.metrics import attach_prometheus_metrics
from common.models import Alert, CloudResource, ResourceMetric
from common.security import get_current_token_payload, require_roles

settings = get_settings()
app = FastAPI(title="CloudBlitz Monitoring & Alert Management Service", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
attach_prometheus_metrics(app, "monitoring-alerts")


@app.on_event("startup")
def on_startup() -> None:
    init_db()


class AlertStatusUpdate(BaseModel):
    status: str = Field(pattern="^(active|acknowledged|resolved)$")


@app.get("/health")
def health():
    return {
        "service": "monitoring-alerts",
        "status": "ok",
        "thresholds": {
            "cpu": settings.CPU_ALERT_THRESHOLD,
            "memory": settings.MEMORY_ALERT_THRESHOLD,
            "disk": settings.DISK_ALERT_THRESHOLD,
        },
    }


@app.get("/alerts")
def list_alerts(
    status: Optional[str] = None,
    severity: Optional[str] = None,
    _payload: dict = Depends(get_current_token_payload),
    db: Session = Depends(get_db),
):
    query = db.query(Alert, CloudResource.name, CloudResource.environment).join(
        CloudResource, CloudResource.id == Alert.resource_id
    )
    if status:
        query = query.filter(Alert.status == status)
    if severity:
        query = query.filter(Alert.severity == severity)
    rows = query.order_by(desc(Alert.triggered_at)).all()
    return {
        "items": [
            {
                "id": a.id,
                "resource_id": a.resource_id,
                "resource_name": rname,
                "environment": env,
                "metric_name": a.metric_name,
                "threshold_value": a.threshold_value,
                "observed_value": a.observed_value,
                "severity": a.severity,
                "status": a.status,
                "message": a.message,
                "triggered_at": a.triggered_at.isoformat(),
                "resolved_at": a.resolved_at.isoformat() if a.resolved_at else None,
            }
            for a, rname, env in rows
        ],
        "active_count": sum(1 for a, _, _ in rows if a.status == "active"),
    }


@app.post("/alerts/evaluate")
def evaluate_alerts(
    token_payload: dict = Depends(require_roles("admin", "engineer")),
    db: Session = Depends(get_db),
):
    """Scan latest resource metrics and generate alerts for threshold breaches."""
    resources = db.query(CloudResource).all()
    created = 0
    for res in resources:
        if res.status != "running":
            continue
        metric = (
            db.query(ResourceMetric)
            .filter(ResourceMetric.resource_id == res.id)
            .order_by(desc(ResourceMetric.recorded_at))
            .first()
        )
        if not metric:
            continue
        checks = [
            ("cpu", metric.cpu_utilization, settings.CPU_ALERT_THRESHOLD, "critical"),
            ("memory", metric.memory_utilization, settings.MEMORY_ALERT_THRESHOLD, "warning"),
            ("disk", metric.disk_utilization, settings.DISK_ALERT_THRESHOLD, "warning"),
        ]
        for metric_name, observed, threshold, severity in checks:
            if observed >= threshold:
                existing = (
                    db.query(Alert)
                    .filter(
                        Alert.resource_id == res.id,
                        Alert.metric_name == metric_name,
                        Alert.status == "active",
                    )
                    .first()
                )
                if not existing:
                    db.add(
                        Alert(
                            resource_id=res.id,
                            metric_name=metric_name,
                            threshold_value=threshold,
                            observed_value=observed,
                            severity=severity,
                            status="active",
                            message=f"{metric_name.upper()} utilization on {res.name} reached {observed:.1f}% (threshold {threshold:.1f}%).",
                            triggered_at=datetime.now(timezone.utc).replace(tzinfo=None),
                        )
                    )
                    created += 1
    db.commit()
    write_audit_log(
        db, "monitoring-alerts", "ALERTS_EVALUATED", int(token_payload["sub"]), "alerts", details=f"created={created}"
    )
    return {"alerts_created": created}


@app.put("/alerts/{alert_id}")
def update_alert_status(
    alert_id: int,
    body: AlertStatusUpdate,
    token_payload: dict = Depends(require_roles("admin", "engineer")),
    db: Session = Depends(get_db),
):
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found.")
    alert.status = body.status
    if body.status == "resolved":
        alert.resolved_at = datetime.now(timezone.utc).replace(tzinfo=None)
    db.commit()
    db.refresh(alert)
    write_audit_log(
        db, "monitoring-alerts", "ALERT_UPDATED", int(token_payload["sub"]), "alert", alert.id, f"status={alert.status}"
    )
    return {"id": alert.id, "status": alert.status}


@app.get("/monitoring/overview")
def monitoring_overview(
    _payload: dict = Depends(get_current_token_payload),
    db: Session = Depends(get_db),
):
    resources = db.query(CloudResource).all()
    series = []
    for res in resources:
        m = (
            db.query(ResourceMetric)
            .filter(ResourceMetric.resource_id == res.id)
            .order_by(desc(ResourceMetric.recorded_at))
            .first()
        )
        if m:
            series.append({
                "resource_id": res.id,
                "name": res.name,
                "environment": res.environment,
                "status": res.status,
                "cpu_utilization": m.cpu_utilization,
                "memory_utilization": m.memory_utilization,
                "disk_utilization": m.disk_utilization,
                "recorded_at": m.recorded_at.isoformat(),
            })
    active_alerts = db.query(Alert).filter(Alert.status == "active").count()
    return {
        "thresholds": {
            "cpu": settings.CPU_ALERT_THRESHOLD,
            "memory": settings.MEMORY_ALERT_THRESHOLD,
            "disk": settings.DISK_ALERT_THRESHOLD,
        },
        "active_alerts": active_alerts,
        "resources": series,
    }
