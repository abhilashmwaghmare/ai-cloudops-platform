"""Service 4: AI Intelligence Engine (Port 8004).

Uses locally hosted Ollama when configured and reachable.
Automatically falls back to a transparent, deterministic rule-based engine
so students always get real analysis without paid API keys.
Never executes cloud infrastructure changes automatically.
"""
from datetime import datetime, timezone
from typing import Optional

import httpx
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import desc
from sqlalchemy.orm import Session

from common.audit import write_audit_log
from common.config import get_settings
from common.database import get_db, init_db
from common.metrics import attach_prometheus_metrics
from common.models import AIRecommendation, Alert, CloudResource, CostRecord, ResourceMetric
from common.pricing import estimate_monthly_cost, suggest_downsize
from common.security import get_current_token_payload, require_roles

settings = get_settings()
app = FastAPI(title="CloudBlitz AI Intelligence Engine", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
attach_prometheus_metrics(app, "ai-intelligence")


@app.on_event("startup")
def on_startup() -> None:
    init_db()


class AssistantQuestionRequest(BaseModel):
    question: str = Field(min_length=3, max_length=1000)


class StatusUpdateRequest(BaseModel):
    status: str = Field(pattern="^(open|accepted|dismissed)$")


def _try_ollama(prompt: str) -> Optional[str]:
    if settings.AI_PROVIDER != "ollama":
        return None
    try:
        with httpx.Client(timeout=settings.OLLAMA_TIMEOUT_SECONDS) as client:
            resp = client.post(
                f"{settings.OLLAMA_BASE_URL.rstrip('/')}/api/generate",
                json={"model": settings.OLLAMA_MODEL, "prompt": prompt, "stream": False},
            )
            if resp.status_code == 200:
                text = (resp.json().get("response") or "").strip()
                if text:
                    return text
    except Exception:
        return None
    return None


def _build_infra_snapshot(db: Session) -> dict:
    resources = db.query(CloudResource).all()
    items = []
    total_cost = 0.0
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
        items.append({
            "id": r.id,
            "name": r.name,
            "type": r.resource_type,
            "instance_type": r.instance_type,
            "environment": r.environment,
            "status": r.status,
            "cpu": m.cpu_utilization if m else 0.0,
            "mem": m.memory_utilization if m else 0.0,
            "disk": m.disk_utilization if m else 0.0,
            "monthly_cost": monthly,
        })
    active_alerts = db.query(Alert).filter(Alert.status == "active").all()
    return {
        "resource_count": len(resources),
        "total_estimated_monthly_cost": round(total_cost, 2),
        "active_alert_count": len(active_alerts),
        "resources": items,
        "alerts": [
            {"metric": a.metric_name, "severity": a.severity, "message": a.message}
            for a in active_alerts[:10]
        ],
    }


@app.get("/health")
def health():
    ollama_reachable = False
    if settings.AI_PROVIDER == "ollama":
        try:
            with httpx.Client(timeout=0.5) as client:
                r = client.get(f"{settings.OLLAMA_BASE_URL.rstrip('/')}/api/tags")
                ollama_reachable = r.status_code == 200
        except Exception:
            ollama_reachable = False
    return {
        "service": "ai-intelligence",
        "status": "ok",
        "configured_provider": settings.AI_PROVIDER,
        "ollama_model": settings.OLLAMA_MODEL,
        "ollama_reachable": ollama_reachable,
        "active_engine": "ollama" if ollama_reachable else "rule_based_fallback",
    }


@app.get("/ai/recommendations")
def list_recommendations(
    status: Optional[str] = None,
    _payload: dict = Depends(get_current_token_payload),
    db: Session = Depends(get_db),
):
    query = db.query(AIRecommendation, CloudResource.name, CloudResource.instance_type).join(
        CloudResource, CloudResource.id == AIRecommendation.resource_id
    )
    if status:
        query = query.filter(AIRecommendation.status == status)
    rows = query.order_by(desc(AIRecommendation.created_at)).all()
    return {
        "items": [
            {
                "id": rec.id,
                "resource_id": rec.resource_id,
                "resource_name": rname,
                "instance_type": itype,
                "title": rec.title,
                "category": rec.category,
                "severity": rec.severity,
                "estimated_monthly_savings": rec.estimated_monthly_savings,
                "explanation": rec.explanation,
                "recommended_action": rec.recommended_action,
                "engine_used": rec.engine_used,
                "status": rec.status,
                "created_at": rec.created_at.isoformat(),
            }
            for rec, rname, itype in rows
        ]
    }


@app.put("/ai/recommendations/{rec_id}")
def update_recommendation_status(
    rec_id: int,
    body: StatusUpdateRequest,
    token_payload: dict = Depends(require_roles("admin", "engineer")),
    db: Session = Depends(get_db),
):
    rec = db.query(AIRecommendation).filter(AIRecommendation.id == rec_id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Recommendation not found.")
    rec.status = body.status
    db.commit()
    db.refresh(rec)
    write_audit_log(
        db, "ai-intelligence", "RECOMMENDATION_UPDATED", int(token_payload["sub"]), "ai_recommendation", rec.id, f"status={rec.status}"
    )
    return {"id": rec.id, "status": rec.status}


@app.post("/ai/analyze")
def run_analysis(
    token_payload: dict = Depends(require_roles("admin", "engineer")),
    db: Session = Depends(get_db),
):
    """Analyze all resources, generate recommendations, and persist to PostgreSQL."""
    resources = db.query(CloudResource).all()
    created = 0
    used_engine = "rule_based_fallback"

    for res in resources:
        metric = (
            db.query(ResourceMetric)
            .filter(ResourceMetric.resource_id == res.id)
            .order_by(desc(ResourceMetric.recorded_at))
            .first()
        )
        if not metric:
            continue
        cost = (
            db.query(CostRecord)
            .filter(CostRecord.resource_id == res.id)
            .order_by(desc(CostRecord.period_start))
            .first()
        )
        monthly = cost.estimated_monthly_cost if cost else estimate_monthly_cost(res.instance_type)

        title = category = severity = explanation = action = None
        savings = 0.0

        if res.status == "available":
            title = f"Review unattached {res.resource_type.upper()} resource {res.name}"
            category = "storage"
            severity = "medium"
            savings = round(monthly * 0.5, 2)
            explanation = f"{res.name} is currently unattached ('available') and continues incurring ~${monthly:.2f}/month estimated cost."
            action = "Create a snapshot for safety, confirm no workload depends on it, and delete or downsize."
        elif res.status == "running" and metric.cpu_utilization < settings.IDLE_CPU_THRESHOLD:
            target, est_save = suggest_downsize(res.instance_type)
            savings = est_save if est_save > 0 else round(monthly * 0.35, 2)
            title = f"Underutilized {res.instance_type or res.resource_type}: {res.name}"
            category = "rightsizing" if target else "idle_resource"
            severity = "high" if monthly >= 80 else "medium"
            explanation = (
                f"{res.name} ({res.environment}) shows low CPU ({metric.cpu_utilization:.1f}%) and "
                f"memory ({metric.memory_utilization:.1f}%) while costing ~${monthly:.2f}/month estimated."
            )
            action = (
                f"Consider downsizing from {res.instance_type} to {target} (review peak load first)."
                if target
                else "Consider scheduling non-production shutdowns during off-hours."
            )
        elif metric.cpu_utilization >= settings.CPU_ALERT_THRESHOLD:
            title = f"High CPU saturation detected on {res.name}"
            category = "anomaly"
            severity = "high"
            savings = 0.0
            explanation = (
                f"{res.name} is running at {metric.cpu_utilization:.1f}% CPU and {metric.memory_utilization:.1f}% RAM, "
                "risking latency spikes or outage."
            )
            action = "Inspect top CPU processes, enable auto-scaling, or evaluate upgrading the instance tier."

        if not title:
            continue

        # Skip duplicate open recommendation for this resource and category
        exists = (
            db.query(AIRecommendation)
            .filter(
                AIRecommendation.resource_id == res.id,
                AIRecommendation.category == category,
                AIRecommendation.status == "open",
            )
            .first()
        )
        if exists:
            continue

        # Optional Ollama enrichment
        ai_prompt = (
            f"You are a concise FinOps advisor. In 2 simple sentences, explain why this cloud finding matters "
            f"and give a safe next step (no automatic changes): {title}. {explanation}"
        )
        ollama_text = _try_ollama(ai_prompt)
        engine = "ollama" if ollama_text else "rule_based_fallback"
        if engine == "ollama":
            used_engine = "ollama"

        db.add(
            AIRecommendation(
                resource_id=res.id,
                title=title,
                category=category,
                severity=severity,
                estimated_monthly_savings=savings,
                explanation=ollama_text or explanation,
                recommended_action=action,
                engine_used=engine,
                status="open",
                created_at=datetime.now(timezone.utc).replace(tzinfo=None),
            )
        )
        created += 1

    db.commit()
    write_audit_log(
        db, "ai-intelligence", "AI_ANALYSIS_RUN", int(token_payload["sub"]), "analysis", details=f"engine={used_engine}, created={created}"
    )
    return {
        "engine_used": used_engine,
        "new_recommendations": created,
        "note": "Recommendations are advisory only and never execute infrastructure changes automatically.",
    }


@app.post("/ai/assistant")
def cloud_assistant(
    body: AssistantQuestionRequest,
    _payload: dict = Depends(get_current_token_payload),
    db: Session = Depends(get_db),
):
    snapshot = _build_infra_snapshot(db)
    q = body.question.lower()

    prompt = (
        "You are CloudBlitz AI CloudOps Assistant for DevOps students. "
        "Answer clearly, concisely, and accurately using ONLY the provided estimated telemetry. "
        "Never invent live AWS billing numbers.\n"
        f"Snapshot: {snapshot}\n"
        f"User question: {body.question}"
    )
    ollama_answer = _try_ollama(prompt)
    if ollama_answer:
        return {"engine_used": "ollama", "answer": ollama_answer, "context_summary": {
            "resource_count": snapshot["resource_count"],
            "total_estimated_monthly_cost": snapshot["total_estimated_monthly_cost"],
            "active_alert_count": snapshot["active_alert_count"],
        }}

    # Transparent rule-based fallback
    idle = [r for r in snapshot["resources"] if r["status"] == "running" and r["cpu"] < settings.IDLE_CPU_THRESHOLD]
    hot = [r for r in snapshot["resources"] if r["cpu"] >= settings.CPU_ALERT_THRESHOLD]
    top_cost = sorted(snapshot["resources"], key=lambda x: x["monthly_cost"], reverse=True)[:3]

    if "cost" in q or "spend" in q or "expensive" in q or "bill" in q or "save" in q:
        top_str = ", ".join(f"{r['name']} (${r['monthly_cost']:.2f}/mo)" for r in top_cost)
        idle_str = ", ".join(r["name"] for r in idle) if idle else "none"
        answer = (
            f"Your estimated monthly expenditure across {snapshot['resource_count']} monitored resources is "
            f"${snapshot['total_estimated_monthly_cost']:.2f} (from demo pricing catalog, not live AWS billing). "
            f"Highest estimated cost resources: {top_str}. "
            f"Underutilized candidates to review for savings: {idle_str}."
        )
    elif "idle" in q or "underutil" in q or "rightsize" in q:
        if idle:
            details = "; ".join(f"{r['name']} ({r['instance_type']}, CPU {r['cpu']:.1f}%)" for r in idle)
            answer = f"I found {len(idle)} idle/underutilized running resource(s) below {settings.IDLE_CPU_THRESHOLD}% CPU: {details}. Consider downsizing or scheduling non-production shutdowns."
        else:
            answer = "No running resources are currently below the idle CPU threshold."
    elif "alert" in q or "incident" in q or "cpu" in q or "high" in q or "anomaly" in q:
        if snapshot["alerts"]:
            summary = " | ".join(f"[{a['severity'].upper()}] {a['message']}" for a in snapshot["alerts"][:3])
            answer = f"There are {snapshot['active_alert_count']} active alert(s): {summary}."
        elif hot:
            answer = f"High utilization detected on: {', '.join(r['name'] for r in hot)}."
        else:
            answer = "All monitored resources are currently within configured alert thresholds."
    else:
        answer = (
            f"CloudOps Summary (Rule-Based Fallback — Ollama not reachable): "
            f"Monitoring {snapshot['resource_count']} resources with an estimated monthly cost of "
            f"${snapshot['total_estimated_monthly_cost']:.2f}. "
            f"Found {len(idle)} underutilized resource(s) and {snapshot['active_alert_count']} active alert(s). "
            "Try asking about costs, idle resources, rightsizing, or active alerts."
        )

    return {
        "engine_used": "rule_based_fallback",
        "answer": answer,
        "context_summary": {
            "resource_count": snapshot["resource_count"],
            "total_estimated_monthly_cost": snapshot["total_estimated_monthly_cost"],
            "active_alert_count": snapshot["active_alert_count"],
        },
    }
