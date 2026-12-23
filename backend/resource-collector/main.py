"""Service 2: Cloud Resource Collector (Port 8002).

Manages cloud resource inventory, CPU/RAM/disk metric ingestion,
local simulated collection, and optional AWS EC2 read-only discovery.
"""
from datetime import datetime, date, timezone
import json
import random
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import desc
from sqlalchemy.orm import Session

from common.audit import write_audit_log
from common.config import get_settings
from common.database import get_db, init_db
from common.metrics import attach_prometheus_metrics
from common.models import CloudResource, CostRecord, ResourceMetric
from common.pricing import estimate_monthly_cost, get_hourly_rate
from common.security import get_current_token_payload, require_roles

settings = get_settings()
app = FastAPI(title="CloudBlitz Resource Collector Service", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
attach_prometheus_metrics(app, "resource-collector")


@app.on_event("startup")
def on_startup() -> None:
    init_db()


class ResourceCreateRequest(BaseModel):
    resource_uid: str = Field(min_length=3, max_length=120)
    name: str = Field(min_length=2, max_length=150)
    resource_type: str = Field(default="ec2")
    provider: str = Field(default="aws")
    region: str = Field(default="ap-south-1")
    instance_type: Optional[str] = "t3.medium"
    environment: str = Field(default="dev")
    status: str = Field(default="running")


class MetricIngestRequest(BaseModel):
    cpu_utilization: float = Field(ge=0.0, le=100.0)
    memory_utilization: float = Field(ge=0.0, le=100.0)
    disk_utilization: float = Field(ge=0.0, le=100.0)
    network_in_mb: float = Field(default=0.0, ge=0.0)
    network_out_mb: float = Field(default=0.0, ge=0.0)


def _latest_metric(db: Session, resource_id: int) -> ResourceMetric | None:
    return (
        db.query(ResourceMetric)
        .filter(ResourceMetric.resource_id == resource_id)
        .order_by(desc(ResourceMetric.recorded_at))
        .first()
    )


def _serialize_resource(db: Session, res: CloudResource) -> dict:
    metric = _latest_metric(db, res.id)
    cost = (
        db.query(CostRecord)
        .filter(CostRecord.resource_id == res.id)
        .order_by(desc(CostRecord.period_start))
        .first()
    )
    return {
        "id": res.id,
        "resource_uid": res.resource_uid,
        "name": res.name,
        "resource_type": res.resource_type,
        "provider": res.provider,
        "region": res.region,
        "instance_type": res.instance_type,
        "environment": res.environment,
        "status": res.status,
        "source_mode": res.source_mode,
        "estimated_monthly_cost": cost.estimated_monthly_cost if cost else estimate_monthly_cost(res.instance_type),
        "latest_metric": {
            "cpu_utilization": metric.cpu_utilization,
            "memory_utilization": metric.memory_utilization,
            "disk_utilization": metric.disk_utilization,
            "network_in_mb": metric.network_in_mb,
            "network_out_mb": metric.network_out_mb,
            "recorded_at": metric.recorded_at.isoformat(),
        }
        if metric
        else None,
        "updated_at": res.updated_at.isoformat() if res.updated_at else None,
    }


@app.get("/health")
def health():
    return {
        "service": "resource-collector",
        "status": "ok",
        "aws_integration_enabled": settings.AWS_INTEGRATION_ENABLED,
    }


@app.get("/resources")
def list_resources(
    environment: Optional[str] = Query(default=None),
    resource_type: Optional[str] = Query(default=None),
    status_filter: Optional[str] = Query(default=None, alias="status"),
    search: Optional[str] = Query(default=None),
    _payload: dict = Depends(get_current_token_payload),
    db: Session = Depends(get_db),
):
    query = db.query(CloudResource)
    if environment:
        query = query.filter(CloudResource.environment == environment)
    if resource_type:
        query = query.filter(CloudResource.resource_type == resource_type)
    if status_filter:
        query = query.filter(CloudResource.status == status_filter)
    if search:
        like_term = f"%{search}%"
        query = query.filter(
            (CloudResource.name.ilike(like_term)) | (CloudResource.resource_uid.ilike(like_term))
        )
    resources = query.order_by(CloudResource.id.asc()).all()
    items = [_serialize_resource(db, r) for r in resources]
    return {"items": items, "total": len(items)}


@app.get("/resources/{resource_id}")
def get_resource(
    resource_id: int,
    _payload: dict = Depends(get_current_token_payload),
    db: Session = Depends(get_db),
):
    res = db.query(CloudResource).filter(CloudResource.id == resource_id).first()
    if not res:
        raise HTTPException(status_code=404, detail="Resource not found.")
    return _serialize_resource(db, res)


@app.post("/resources", status_code=201)
def create_resource(
    body: ResourceCreateRequest,
    token_payload: dict = Depends(require_roles("admin", "engineer")),
    db: Session = Depends(get_db),
):
    if db.query(CloudResource).filter(CloudResource.resource_uid == body.resource_uid).first():
        raise HTTPException(status_code=400, detail="resource_uid already exists.")
    res = CloudResource(
        resource_uid=body.resource_uid,
        name=body.name,
        resource_type=body.resource_type,
        provider=body.provider,
        region=body.region,
        instance_type=body.instance_type,
        environment=body.environment,
        status=body.status,
        source_mode="simulated",
        tags_json=json.dumps({"created_by": token_payload.get("full_name", "user")}),
    )
    db.add(res)
    db.flush()
    today = date.today()
    db.add(
        CostRecord(
            resource_id=res.id,
            period_start=today.replace(day=1),
            period_end=today,
            estimated_monthly_cost=estimate_monthly_cost(res.instance_type),
            hourly_rate=get_hourly_rate(res.instance_type),
            source_note="Estimated (Configurable Pricing Catalog)",
        )
    )
    db.add(
        ResourceMetric(
            resource_id=res.id,
            cpu_utilization=12.5,
            memory_utilization=28.0,
            disk_utilization=32.0,
            network_in_mb=18.4,
            network_out_mb=12.1,
        )
    )
    db.commit()
    db.refresh(res)
    write_audit_log(
        db, "resource-collector", "RESOURCE_CREATED", int(token_payload["sub"]), "cloud_resource", res.id, res.name
    )
    return _serialize_resource(db, res)


@app.delete("/resources/{resource_id}")
def delete_resource(
    resource_id: int,
    token_payload: dict = Depends(require_roles("admin", "engineer")),
    db: Session = Depends(get_db),
):
    res = db.query(CloudResource).filter(CloudResource.id == resource_id).first()
    if not res:
        raise HTTPException(status_code=404, detail="Resource not found.")
    name = res.name
    db.delete(res)
    db.commit()
    write_audit_log(
        db, "resource-collector", "RESOURCE_DELETED", int(token_payload["sub"]), "cloud_resource", resource_id, name
    )
    return {"message": f"Deleted resource '{name}'."}


@app.get("/resources/{resource_id}/metrics")
def get_resource_metrics(
    resource_id: int,
    limit: int = 30,
    _payload: dict = Depends(get_current_token_payload),
    db: Session = Depends(get_db),
):
    metrics = (
        db.query(ResourceMetric)
        .filter(ResourceMetric.resource_id == resource_id)
        .order_by(desc(ResourceMetric.recorded_at))
        .limit(min(limit, 200))
        .all()
    )
    metrics.reverse()
    return {
        "resource_id": resource_id,
        "items": [
            {
                "id": m.id,
                "cpu_utilization": m.cpu_utilization,
                "memory_utilization": m.memory_utilization,
                "disk_utilization": m.disk_utilization,
                "network_in_mb": m.network_in_mb,
                "network_out_mb": m.network_out_mb,
                "recorded_at": m.recorded_at.isoformat(),
            }
            for m in metrics
        ],
    }


@app.post("/resources/{resource_id}/metrics", status_code=201)
def ingest_metric(
    resource_id: int,
    body: MetricIngestRequest,
    _payload: dict = Depends(require_roles("admin", "engineer")),
    db: Session = Depends(get_db),
):
    res = db.query(CloudResource).filter(CloudResource.id == resource_id).first()
    if not res:
        raise HTTPException(status_code=404, detail="Resource not found.")
    metric = ResourceMetric(
        resource_id=resource_id,
        cpu_utilization=body.cpu_utilization,
        memory_utilization=body.memory_utilization,
        disk_utilization=body.disk_utilization,
        network_in_mb=body.network_in_mb,
        network_out_mb=body.network_out_mb,
        recorded_at=datetime.now(timezone.utc).replace(tzinfo=None),
    )
    db.add(metric)
    db.commit()
    db.refresh(metric)
    return {"id": metric.id, "recorded_at": metric.recorded_at.isoformat()}


@app.post("/collect/simulate")
def simulate_collection(
    token_payload: dict = Depends(require_roles("admin", "engineer")),
    db: Session = Depends(get_db),
):
    """Generate fresh realistic metrics for all simulated resources."""
    resources = db.query(CloudResource).all()
    updated = 0
    for res in resources:
        prev = _latest_metric(db, res.id)
        if res.status == "stopped":
            cpu, mem, disk = 0.0, 0.0, prev.disk_utilization if prev else 25.0
        else:
            base_cpu = prev.cpu_utilization if prev else 35.0
            base_mem = prev.memory_utilization if prev else 45.0
            base_disk = prev.disk_utilization if prev else 40.0
            cpu = round(max(1.0, min(98.0, base_cpu + random.uniform(-6.0, 6.0))), 2)
            mem = round(max(2.0, min(98.0, base_mem + random.uniform(-4.0, 4.0))), 2)
            disk = round(max(5.0, min(98.0, base_disk + random.uniform(-1.0, 1.5))), 2)
        db.add(
            ResourceMetric(
                resource_id=res.id,
                cpu_utilization=cpu,
                memory_utilization=mem,
                disk_utilization=disk,
                network_in_mb=round(random.uniform(5.0, 350.0) if res.status == "running" else 0.0, 2),
                network_out_mb=round(random.uniform(3.0, 250.0) if res.status == "running" else 0.0, 2),
                recorded_at=datetime.now(timezone.utc).replace(tzinfo=None),
            )
        )
        updated += 1
    db.commit()
    write_audit_log(
        db, "resource-collector", "SIMULATED_COLLECTION", int(token_payload["sub"]), "metrics", details=f"Collected {updated} resources"
    )
    return {"mode": "simulated", "resources_collected": updated}


@app.post("/collect/aws")
def collect_aws_ec2(
    token_payload: dict = Depends(require_roles("admin", "engineer")),
    db: Session = Depends(get_db),
):
    """Optional read-only AWS EC2 discovery using boto3 (disabled by default)."""
    if not settings.AWS_INTEGRATION_ENABLED:
        return {
            "mode": "disabled",
            "message": "AWS integration is disabled in Local Student Mode. Set AWS_INTEGRATION_ENABLED=true and attach read-only IAM credentials to enable.",
            "discovered": 0,
        }
    try:
        import boto3
        ec2 = boto3.client("ec2", region_name=settings.AWS_REGION)
        response = ec2.describe_instances()
        discovered = 0
        for reservation in response.get("Reservations", []):
            for inst in reservation.get("Instances", []):
                uid = inst["InstanceId"]
                if not db.query(CloudResource).filter(CloudResource.resource_uid == uid).first():
                    tags = {t["Key"]: t["Value"] for t in inst.get("Tags", [])}
                    db.add(
                        CloudResource(
                            resource_uid=uid,
                            name=tags.get("Name", uid),
                            resource_type="ec2",
                            provider="aws",
                            region=settings.AWS_REGION,
                            instance_type=inst.get("InstanceType", "t3.micro"),
                            environment=tags.get("Environment", "aws"),
                            status=inst.get("State", {}).get("Name", "running"),
                            source_mode="aws_live",
                            tags_json=json.dumps(tags),
                        )
                    )
                    discovered += 1
        db.commit()
        write_audit_log(
            db, "resource-collector", "AWS_EC2_COLLECT", int(token_payload["sub"]), "aws", details=f"Discovered {discovered} EC2 instances"
        )
        return {"mode": "aws_live", "discovered": discovered}
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"AWS discovery failed: {exc}") from exc


@app.get("/metrics/summary")
def metrics_summary(
    _payload: dict = Depends(get_current_token_payload),
    db: Session = Depends(get_db),
):
    resources = db.query(CloudResource).all()
    cpus, mems, disks = [], [], []
    idle_count = 0
    for r in resources:
        m = _latest_metric(db, r.id)
        if m and r.status == "running":
            cpus.append(m.cpu_utilization)
            mems.append(m.memory_utilization)
            disks.append(m.disk_utilization)
            if m.cpu_utilization < settings.IDLE_CPU_THRESHOLD:
                idle_count += 1
    return {
        "total_resources": len(resources),
        "running_resources": sum(1 for r in resources if r.status == "running"),
        "idle_resources": idle_count,
        "avg_cpu_utilization": round(sum(cpus) / len(cpus), 2) if cpus else 0.0,
        "avg_memory_utilization": round(sum(mems) / len(mems), 2) if mems else 0.0,
        "avg_disk_utilization": round(sum(disks) / len(disks), 2) if disks else 0.0,
    }
