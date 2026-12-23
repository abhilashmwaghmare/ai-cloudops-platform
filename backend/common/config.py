"""Centralized environment-driven configuration."""
import os
from functools import lru_cache


class Settings:
    APP_NAME: str = "CloudBlitz AI CloudOps Platform"
    APP_ENV: str = os.getenv("APP_ENV", "development")
    APP_MODE: str = os.getenv("APP_MODE", "local_student")
    DEMO_MODE: bool = os.getenv("DEMO_MODE", "true").lower() == "true"

    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg2://cloudops:cloudops_local_dev_password@localhost:5432/ai_cloudops",
    )

    JWT_SECRET_KEY: str = os.getenv(
        "JWT_SECRET_KEY",
        "dev-only-secret-change-in-production-cloudblitz-2026",
    )
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = int(
        os.getenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES", "120")
    )

    CORS_ORIGINS: list[str] = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS", "http://localhost:5173,http://localhost:3000,http://localhost"
        ).split(",")
        if origin.strip()
    ]

    # Microservice internal URLs
    AUTH_SERVICE_URL: str = os.getenv("AUTH_SERVICE_URL", "http://localhost:8001")
    RESOURCE_COLLECTOR_URL: str = os.getenv("RESOURCE_COLLECTOR_URL", "http://localhost:8002")
    COST_ANALYSIS_URL: str = os.getenv("COST_ANALYSIS_URL", "http://localhost:8003")
    AI_INTELLIGENCE_URL: str = os.getenv("AI_INTELLIGENCE_URL", "http://localhost:8004")
    MONITORING_ALERTS_URL: str = os.getenv("MONITORING_ALERTS_URL", "http://localhost:8005")
    REPORTING_SERVICE_URL: str = os.getenv("REPORTING_SERVICE_URL", "http://localhost:8006")

    # AI settings
    AI_PROVIDER: str = os.getenv("AI_PROVIDER", "ollama")
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
    OLLAMA_TIMEOUT_SECONDS: int = int(os.getenv("OLLAMA_TIMEOUT_SECONDS", "10"))

    # Alert & Cost Thresholds
    CPU_ALERT_THRESHOLD: float = float(os.getenv("CPU_ALERT_THRESHOLD", "80.0"))
    MEMORY_ALERT_THRESHOLD: float = float(os.getenv("MEMORY_ALERT_THRESHOLD", "85.0"))
    DISK_ALERT_THRESHOLD: float = float(os.getenv("DISK_ALERT_THRESHOLD", "85.0"))
    IDLE_CPU_THRESHOLD: float = float(os.getenv("IDLE_CPU_THRESHOLD", "10.0"))

    # Optional AWS integration
    AWS_INTEGRATION_ENABLED: bool = (
        os.getenv("AWS_INTEGRATION_ENABLED", "false").lower() == "true"
    )
    AWS_REGION: str = os.getenv("AWS_REGION", "ap-south-1")

    REPORTS_DIR: str = os.getenv("REPORTS_DIR", "/tmp/cloudops_reports")


@lru_cache
def get_settings() -> Settings:
    return Settings()
