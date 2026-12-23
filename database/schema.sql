-- =============================================================================
-- CloudBlitz AI CloudOps Platform - PostgreSQL Relational Schema
-- Matches SQLAlchemy ORM definitions in backend/common/models.py
-- =============================================================================

CREATE TABLE IF NOT EXISTS roles (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) UNIQUE NOT NULL,
    description VARCHAR(255),
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    full_name VARCHAR(150) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role_id INTEGER NOT NULL REFERENCES roles(id),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS audit_logs (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    service_name VARCHAR(80) NOT NULL,
    action VARCHAR(120) NOT NULL,
    entity_type VARCHAR(80),
    entity_id VARCHAR(80),
    details TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS cloud_resources (
    id SERIAL PRIMARY KEY,
    resource_uid VARCHAR(120) UNIQUE NOT NULL,
    name VARCHAR(150) NOT NULL,
    resource_type VARCHAR(50) NOT NULL,
    provider VARCHAR(30) NOT NULL DEFAULT 'aws',
    region VARCHAR(50) NOT NULL DEFAULT 'ap-south-1',
    instance_type VARCHAR(50),
    environment VARCHAR(40) NOT NULL DEFAULT 'dev',
    status VARCHAR(30) NOT NULL DEFAULT 'running',
    source_mode VARCHAR(30) NOT NULL DEFAULT 'simulated',
    tags_json TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS resource_metrics (
    id SERIAL PRIMARY KEY,
    resource_id INTEGER NOT NULL REFERENCES cloud_resources(id) ON DELETE CASCADE,
    cpu_utilization DOUBLE PRECISION NOT NULL,
    memory_utilization DOUBLE PRECISION NOT NULL,
    disk_utilization DOUBLE PRECISION NOT NULL,
    network_in_mb DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    network_out_mb DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    recorded_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS cost_records (
    id SERIAL PRIMARY KEY,
    resource_id INTEGER NOT NULL REFERENCES cloud_resources(id) ON DELETE CASCADE,
    period_start DATE NOT NULL,
    period_end DATE NOT NULL,
    estimated_monthly_cost DOUBLE PRECISION NOT NULL,
    hourly_rate DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    currency VARCHAR(10) NOT NULL DEFAULT 'USD',
    source_note VARCHAR(120) NOT NULL DEFAULT 'Estimated from configurable pricing catalog',
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS optimization_history (
    id SERIAL PRIMARY KEY,
    resource_id INTEGER NOT NULL REFERENCES cloud_resources(id) ON DELETE CASCADE,
    approved_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
    action_taken VARCHAR(255) NOT NULL,
    before_monthly_cost DOUBLE PRECISION NOT NULL,
    after_monthly_cost DOUBLE PRECISION NOT NULL,
    monthly_savings DOUBLE PRECISION NOT NULL,
    status VARCHAR(30) NOT NULL DEFAULT 'simulated_applied',
    executed_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS ai_recommendations (
    id SERIAL PRIMARY KEY,
    resource_id INTEGER NOT NULL REFERENCES cloud_resources(id) ON DELETE CASCADE,
    title VARCHAR(200) NOT NULL,
    category VARCHAR(60) NOT NULL,
    severity VARCHAR(20) NOT NULL DEFAULT 'medium',
    estimated_monthly_savings DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    explanation TEXT NOT NULL,
    recommended_action TEXT NOT NULL,
    engine_used VARCHAR(50) NOT NULL DEFAULT 'rule_based_fallback',
    status VARCHAR(30) NOT NULL DEFAULT 'open',
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS alerts (
    id SERIAL PRIMARY KEY,
    resource_id INTEGER NOT NULL REFERENCES cloud_resources(id) ON DELETE CASCADE,
    metric_name VARCHAR(50) NOT NULL,
    threshold_value DOUBLE PRECISION NOT NULL,
    observed_value DOUBLE PRECISION NOT NULL,
    severity VARCHAR(20) NOT NULL DEFAULT 'warning',
    status VARCHAR(20) NOT NULL DEFAULT 'active',
    message TEXT NOT NULL,
    triggered_at TIMESTAMP NOT NULL DEFAULT NOW(),
    resolved_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS reports (
    id SERIAL PRIMARY KEY,
    created_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
    report_type VARCHAR(40) NOT NULL,
    title VARCHAR(200) NOT NULL,
    period_start DATE NOT NULL,
    period_end DATE NOT NULL,
    summary_json TEXT NOT NULL,
    file_path VARCHAR(500),
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS ix_resource_metrics_res_time ON resource_metrics (resource_id, recorded_at);
CREATE INDEX IF NOT EXISTS ix_alerts_status ON alerts (status);
CREATE INDEX IF NOT EXISTS ix_ai_recommendations_status ON ai_recommendations (status);
CREATE INDEX IF NOT EXISTS ix_audit_logs_created_at ON audit_logs (created_at);
