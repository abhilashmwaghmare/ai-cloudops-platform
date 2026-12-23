"""Idempotent seed script for Local Student Mode demonstrations.

Populates roles, demo users, simulated cloud resources, historical metrics,
estimated cost records, AI recommendations, alerts, optimization history,
and an initial summary report.
"""
from datetime import datetime, timedelta, date, timezone
import json
import os
import random
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../backend")))

from common.database import SessionLocal, init_db
from common.models import (
    Role,
    User,
    CloudResource,
    ResourceMetric,
    CostRecord,
    AIRecommendation,
    Alert,
    OptimizationHistory,
    Report,
    AuditLog,
)
from common.pricing import estimate_monthly_cost, get_hourly_rate
from common.security import hash_password


SAMPLE_RESOURCES = [
    ("i-0a1b2c3d4e5f00001", "prod-web-server-01", "ec2", "ap-south-1", "m5.xlarge", "prod", "running", 74.0, 68.0, 52.0),
    ("i-0a1b2c3d4e5f00002", "prod-api-gateway-02", "ec2", "ap-south-1", "c5.xlarge", "prod", "running", 86.5, 88.2, 61.0),
    ("i-0a1b2c3d4e5f00003", "staging-app-server", "ec2", "ap-south-1", "m5.large", "staging", "running", 6.2, 18.4, 34.0),
    ("i-0a1b2c3d4e5f00004", "dev-jenkins-runner", "ec2", "ap-south-1", "t3.large", "dev", "running", 4.1, 14.0, 48.0),
    ("i-0a1b2c3d4e5f00005", "analytics-worker-01", "ec2", "us-east-1", "m5.2xlarge", "prod", "running", 8.5, 22.1, 55.0),
    ("i-0a1b2c3d4e5f00006", "qa-testing-node", "ec2", "ap-south-1", "t3.medium", "qa", "stopped", 0.0, 0.0, 29.0),
    ("rds-0a1b2c3d000007", "prod-postgres-primary", "rds", "ap-south-1", "db.m5.large", "prod", "running", 58.0, 72.5, 67.0),
    ("rds-0a1b2c3d000008", "dev-mysql-sandbox", "rds", "ap-south-1", "db.t3.medium", "dev", "running", 5.4, 16.0, 24.0),
    ("vol-0a1b2c3d000009", "orphan-backup-ebs-1tb", "ebs", "ap-south-1", "gp3-1tb", "dev", "available", 1.2, 0.0, 82.0),
    ("s3-0a1b2c3d000010", "cloudblitz-logs-archive", "s3", "ap-south-1", "s3-standard-500gb", "prod", "running", 3.0, 0.0, 76.0),
]


def seed_database() -> None:
    init_db()
    db = SessionLocal()
    try:
        # 1. Roles
        role_defs = [
            ("admin", "Full platform administration, user management, and configuration"),
            ("engineer", "Cloud & DevOps engineer with optimization and alert permissions"),
            ("viewer", "Read-only observer for dashboards and reports"),
        ]
        roles: dict[str, Role] = {}
        for name, desc in role_defs:
            role = db.query(Role).filter(Role.name == name).first()
            if not role:
                role = Role(name=name, description=desc)
                db.add(role)
                db.flush()
            roles[name] = role

        # 2. Demo Users (passwords are clearly demo-only for local student mode)
        user_defs = [
            ("admin@cloudblitz.io", "CloudBlitz Admin", "Admin@123", "admin"),
            ("engineer@cloudblitz.io", "DevOps Engineer", "Engineer@123", "engineer"),
            ("student@cloudblitz.io", "Student Viewer", "Student@123", "viewer"),
        ]
        admin_user = None
        for email, full_name, password, role_name in user_defs:
            user = db.query(User).filter(User.email == email).first()
            if not user:
                user = User(
                    email=email,
                    full_name=full_name,
                    password_hash=hash_password(password),
                    role_id=roles[role_name].id,
                    is_active=True,
                )
                db.add(user)
                db.flush()
            if role_name == "admin":
                admin_user = user

        # 3. Cloud Resources + 14 days of metrics + Cost Records
        if db.query(CloudResource).count() == 0:
            rng = random.Random(42)
            now = datetime.now(timezone.utc).replace(tzinfo=None)
            today = date.today()
            created_resources: list[tuple[CloudResource, float, float, float]] = []

            for uid, name, rtype, region, itype, env, status, cpu, mem, disk in SAMPLE_RESOURCES:
                res = CloudResource(
                    resource_uid=uid,
                    name=name,
                    resource_type=rtype,
                    provider="aws",
                    region=region,
                    instance_type=itype,
                    environment=env,
                    status=status,
                    source_mode="simulated",
                    tags_json=json.dumps({"owner": "cloudblitz-training", "env": env, "demo": True}),
                )
                db.add(res)
                db.flush()
                created_resources.append((res, cpu, mem, disk))

                # 12 historical metric snapshots per resource (every 2 hours over 24h)
                for step in range(12, -1, -1):
                    ts = now - timedelta(hours=step * 2)
                    if status == "stopped":
                        c_val, m_val, d_val = 0.0, 0.0, disk
                    else:
                        jitter = rng.uniform(-4.0, 4.0)
                        c_val = round(max(0.5, min(99.0, cpu + jitter)), 2)
                        m_val = round(max(0.0, min(99.0, mem + rng.uniform(-3.0, 3.0))), 2)
                        d_val = round(max(5.0, min(98.0, disk + rng.uniform(-1.5, 1.5))), 2)
                    db.add(
                        ResourceMetric(
                            resource_id=res.id,
                            cpu_utilization=c_val,
                            memory_utilization=m_val,
                            disk_utilization=d_val,
                            network_in_mb=round(rng.uniform(5.0, 420.0) if status == "running" else 0.0, 2),
                            network_out_mb=round(rng.uniform(3.0, 280.0) if status == "running" else 0.0, 2),
                            recorded_at=ts,
                        )
                    )

                # Historical cost records for past 6 months (exact calendar month math)
                monthly_cost = estimate_monthly_cost(itype)
                hourly = get_hourly_rate(itype)
                for months_ago in range(5, -1, -1):
                    total_months = (today.year * 12 + (today.month - 1)) - months_ago
                    yr, mo = divmod(total_months, 12)
                    start = date(yr, mo + 1, 1)
                    end = start + timedelta(days=27)
                    factor = 0.88 + (months_ago % 3) * 0.06 if months_ago > 0 else 1.0
                    db.add(
                        CostRecord(
                            resource_id=res.id,
                            period_start=start,
                            period_end=end,
                            estimated_monthly_cost=round(monthly_cost * factor, 2),
                            hourly_rate=hourly,
                            currency="USD",
                            source_note="Estimated (Demo Pricing Catalog - Not Live AWS Billing)",
                        )
                    )

            # 4. Initial Alerts
            api_gw = next(r for r, *_ in created_resources if r.name == "prod-api-gateway-02")
            db.add(
                Alert(
                    resource_id=api_gw.id,
                    metric_name="cpu",
                    threshold_value=80.0,
                    observed_value=86.5,
                    severity="critical",
                    status="active",
                    message="CPU utilization on prod-api-gateway-02 exceeded 80% threshold (86.5%).",
                )
            )
            db.add(
                Alert(
                    resource_id=api_gw.id,
                    metric_name="memory",
                    threshold_value=85.0,
                    observed_value=88.2,
                    severity="warning",
                    status="active",
                    message="Memory utilization on prod-api-gateway-02 reached 88.2% (threshold 85%).",
                )
            )
            worker = next(r for r, *_ in created_resources if r.name == "analytics-worker-01")
            db.add(
                Alert(
                    resource_id=worker.id,
                    metric_name="anomaly",
                    threshold_value=10.0,
                    observed_value=8.5,
                    severity="info",
                    status="active",
                    message="Sustained low CPU (8.5%) on high-cost m5.2xlarge instance detected.",
                )
            )

            # 5. Initial AI Recommendations (clearly labeled rule-based seed)
            staging = next(r for r, *_ in created_resources if r.name == "staging-app-server")
            db.add(
                AIRecommendation(
                    resource_id=worker.id,
                    title="Rightsize m5.2xlarge analytics worker to m5.xlarge",
                    category="rightsizing",
                    severity="high",
                    estimated_monthly_savings=140.16,
                    explanation="analytics-worker-01 averages 8.5% CPU and 22.1% RAM, indicating significant over-provisioning on an m5.2xlarge instance.",
                    recommended_action="Downsize from m5.2xlarge to m5.xlarge during a maintenance window after verifying peak batch memory requirements.",
                    engine_used="rule_based_fallback",
                    status="open",
                )
            )
            db.add(
                AIRecommendation(
                    resource_id=staging.id,
                    title="Downsize idle staging-app-server & add stop/start schedule",
                    category="idle_resource",
                    severity="medium",
                    estimated_monthly_savings=39.71,
                    explanation="staging-app-server runs 24/7 with only 6.2% CPU utilization. Non-production environments rarely need overnight uptime.",
                    recommended_action="Rightsize m5.large to t3.medium and schedule stop/start outside working hours.",
                    engine_used="rule_based_fallback",
                    status="open",
                )
            )
            orphan = next(r for r, *_ in created_resources if r.name == "orphan-backup-ebs-1tb")
            db.add(
                AIRecommendation(
                    resource_id=orphan.id,
                    title="Review unattached 1TB EBS volume",
                    category="storage",
                    severity="medium",
                    estimated_monthly_savings=40.0,
                    explanation="orphan-backup-ebs-1tb is in 'available' (unattached) state and continues incurring estimated monthly storage charges.",
                    recommended_action="Snapshot the volume for archival if needed, then reduce capacity or delete after team approval.",
                    engine_used="rule_based_fallback",
                    status="open",
                )
            )

            # 6. Initial Optimization History
            qa = next(r for r, *_ in created_resources if r.name == "qa-testing-node")
            db.add(
                OptimizationHistory(
                    resource_id=qa.id,
                    approved_by=admin_user.id if admin_user else None,
                    action_taken="Stopped unused QA EC2 node overnight (simulated)",
                    before_monthly_cost=30.37,
                    after_monthly_cost=10.12,
                    monthly_savings=20.25,
                    status="simulated_applied",
                )
            )

            # 7. Initial Report
            db.add(
                Report(
                    created_by=admin_user.id if admin_user else None,
                    report_type="monthly",
                    title="Baseline Monthly CloudOps Summary (Demo Mode)",
                    period_start=today.replace(day=1),
                    period_end=today,
                    summary_json=json.dumps({
                        "total_resources": len(SAMPLE_RESOURCES),
                        "note": "Seeded demo baseline using estimated on-demand pricing catalog.",
                    }),
                )
            )

            # 8. Audit Log
            db.add(
                AuditLog(
                    user_id=admin_user.id if admin_user else None,
                    service_name="seed-script",
                    action="DATABASE_SEEDED",
                    entity_type="platform",
                    details="Initialized CloudBlitz AI CloudOps demo dataset.",
                )
            )

        db.commit()
        print("Seed completed successfully.")
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
