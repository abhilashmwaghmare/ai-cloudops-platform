"""Relational SQLAlchemy ORM models shared across the AI CloudOps platform.

Each microservice owns a dedicated subset of tables logically while sharing
a single PostgreSQL database for beginner-friendly local deployment.
"""
from datetime import datetime, date, timezone
from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from common.database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


# ---- Owned by Service 1: Auth & User Management ----
class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False, index=True)
    description = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=_utcnow, nullable=False)

    users = relationship("User", back_populates="role")


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    full_name = Column(String(150), nullable=False)
    password_hash = Column(String(255), nullable=False)
    role_id = Column(Integer, ForeignKey("roles.id"), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=_utcnow, nullable=False)
    updated_at = Column(DateTime, default=_utcnow, onupdate=_utcnow, nullable=False)

    role = relationship("Role", back_populates="users")
    audit_logs = relationship("AuditLog", back_populates="user")
    reports = relationship("Report", back_populates="creator")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    service_name = Column(String(80), nullable=False, index=True)
    action = Column(String(120), nullable=False)
    entity_type = Column(String(80), nullable=True)
    entity_id = Column(String(80), nullable=True)
    details = Column(Text, nullable=True)
    created_at = Column(DateTime, default=_utcnow, nullable=False, index=True)

    user = relationship("User", back_populates="audit_logs")


# ---- Owned by Service 2: Cloud Resource Collector ----
class CloudResource(Base):
    __tablename__ = "cloud_resources"

    id = Column(Integer, primary_key=True, index=True)
    resource_uid = Column(String(120), unique=True, nullable=False, index=True)
    name = Column(String(150), nullable=False)
    resource_type = Column(String(50), nullable=False, index=True)  # ec2, rds, s3, ebs, lambda
    provider = Column(String(30), default="aws", nullable=False)
    region = Column(String(50), default="ap-south-1", nullable=False)
    instance_type = Column(String(50), nullable=True)
    environment = Column(String(40), default="dev", nullable=False, index=True)
    status = Column(String(30), default="running", nullable=False, index=True)
    source_mode = Column(String(30), default="simulated", nullable=False)  # simulated | aws_live
    tags_json = Column(Text, nullable=True)
    created_at = Column(DateTime, default=_utcnow, nullable=False)
    updated_at = Column(DateTime, default=_utcnow, onupdate=_utcnow, nullable=False)

    metrics = relationship("ResourceMetric", back_populates="resource", cascade="all, delete-orphan")
    cost_records = relationship("CostRecord", back_populates="resource", cascade="all, delete-orphan")
    recommendations = relationship("AIRecommendation", back_populates="resource", cascade="all, delete-orphan")
    alerts = relationship("Alert", back_populates="resource", cascade="all, delete-orphan")
    optimizations = relationship("OptimizationHistory", back_populates="resource", cascade="all, delete-orphan")


class ResourceMetric(Base):
    __tablename__ = "resource_metrics"

    id = Column(Integer, primary_key=True, index=True)
    resource_id = Column(Integer, ForeignKey("cloud_resources.id", ondelete="CASCADE"), nullable=False, index=True)
    cpu_utilization = Column(Float, nullable=False)
    memory_utilization = Column(Float, nullable=False)
    disk_utilization = Column(Float, nullable=False)
    network_in_mb = Column(Float, default=0.0, nullable=False)
    network_out_mb = Column(Float, default=0.0, nullable=False)
    recorded_at = Column(DateTime, default=_utcnow, nullable=False, index=True)

    resource = relationship("CloudResource", back_populates="metrics")

    __table_args__ = (
        Index("ix_resource_metrics_res_time", "resource_id", "recorded_at"),
    )


# ---- Owned by Service 3: Cost Analysis & Optimization ----
class CostRecord(Base):
    __tablename__ = "cost_records"

    id = Column(Integer, primary_key=True, index=True)
    resource_id = Column(Integer, ForeignKey("cloud_resources.id", ondelete="CASCADE"), nullable=False, index=True)
    period_start = Column(Date, nullable=False, default=date.today)
    period_end = Column(Date, nullable=False, default=date.today)
    estimated_monthly_cost = Column(Float, nullable=False)
    hourly_rate = Column(Float, default=0.0, nullable=False)
    currency = Column(String(10), default="USD", nullable=False)
    source_note = Column(String(120), default="Estimated from configurable pricing catalog", nullable=False)
    created_at = Column(DateTime, default=_utcnow, nullable=False)

    resource = relationship("CloudResource", back_populates="cost_records")


class OptimizationHistory(Base):
    __tablename__ = "optimization_history"

    id = Column(Integer, primary_key=True, index=True)
    resource_id = Column(Integer, ForeignKey("cloud_resources.id", ondelete="CASCADE"), nullable=False, index=True)
    approved_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    action_taken = Column(String(255), nullable=False)
    before_monthly_cost = Column(Float, nullable=False)
    after_monthly_cost = Column(Float, nullable=False)
    monthly_savings = Column(Float, nullable=False)
    status = Column(String(30), default="simulated_applied", nullable=False)  # proposed | approved | simulated_applied | dismissed
    executed_at = Column(DateTime, default=_utcnow, nullable=False)

    resource = relationship("CloudResource", back_populates="optimizations")


# ---- Owned by Service 4: AI Intelligence Engine ----
class AIRecommendation(Base):
    __tablename__ = "ai_recommendations"

    id = Column(Integer, primary_key=True, index=True)
    resource_id = Column(Integer, ForeignKey("cloud_resources.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    category = Column(String(60), nullable=False)  # rightsizing | idle_resource | storage | scheduling | anomaly
    severity = Column(String(20), default="medium", nullable=False)  # low | medium | high
    estimated_monthly_savings = Column(Float, default=0.0, nullable=False)
    explanation = Column(Text, nullable=False)
    recommended_action = Column(Text, nullable=False)
    engine_used = Column(String(50), default="rule_based_fallback", nullable=False)  # ollama | rule_based_fallback
    status = Column(String(30), default="open", nullable=False, index=True)  # open | accepted | dismissed
    created_at = Column(DateTime, default=_utcnow, nullable=False)

    resource = relationship("CloudResource", back_populates="recommendations")


# ---- Owned by Service 5: Monitoring & Alert Management ----
class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    resource_id = Column(Integer, ForeignKey("cloud_resources.id", ondelete="CASCADE"), nullable=False, index=True)
    metric_name = Column(String(50), nullable=False)  # cpu | memory | disk | anomaly
    threshold_value = Column(Float, nullable=False)
    observed_value = Column(Float, nullable=False)
    severity = Column(String(20), default="warning", nullable=False)  # info | warning | critical
    status = Column(String(20), default="active", nullable=False, index=True)  # active | acknowledged | resolved
    message = Column(Text, nullable=False)
    triggered_at = Column(DateTime, default=_utcnow, nullable=False, index=True)
    resolved_at = Column(DateTime, nullable=True)

    resource = relationship("CloudResource", back_populates="alerts")


# ---- Owned by Service 6: Reporting & Analytics ----
class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    created_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    report_type = Column(String(40), nullable=False, index=True)  # daily | monthly | cost_summary
    title = Column(String(200), nullable=False)
    period_start = Column(Date, nullable=False)
    period_end = Column(Date, nullable=False)
    summary_json = Column(Text, nullable=False)
    file_path = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=_utcnow, nullable=False)

    creator = relationship("User", back_populates="reports")
