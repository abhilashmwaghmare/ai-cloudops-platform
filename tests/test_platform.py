"""Automated tests covering core CloudOps platform modules and services."""
import importlib.util
import os
import sys

os.environ.setdefault("DATABASE_URL", "sqlite:///./test_cloudops.db")
os.environ.setdefault("JWT_SECRET_KEY", "unit-test-secret-key-cloudblitz-2026")
os.environ.setdefault("AI_PROVIDER", "rule_based")

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BACKEND = os.path.join(ROOT, "backend")
if BACKEND not in sys.path:
    sys.path.insert(0, BACKEND)

from fastapi.testclient import TestClient  # noqa: E402
from common.pricing import estimate_monthly_cost, suggest_downsize  # noqa: E402
from common.security import hash_password, verify_password, create_access_token, decode_access_token  # noqa: E402


def _load_service_app(service_dir: str):
    path = os.path.join(BACKEND, service_dir, "main.py")
    spec = importlib.util.spec_from_file_location(f"{service_dir}_main", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod.app


def test_password_hashing_and_jwt():
    hashed = hash_password("Secret@123")
    assert hashed != "Secret@123"
    assert verify_password("Secret@123", hashed)
    assert not verify_password("WrongPass", hashed)

    token = create_access_token("1", "admin", "CloudBlitz Admin")
    payload = decode_access_token(token)
    assert payload["sub"] == "1"
    assert payload["role"] == "admin"


def test_pricing_estimates_and_downsize():
    assert estimate_monthly_cost("m5.2xlarge") > estimate_monthly_cost("m5.xlarge")
    target, savings = suggest_downsize("m5.2xlarge")
    assert target == "m5.xlarge"
    assert savings > 0


def test_auth_and_resource_flow():
    # Ensure DB seeded cleanly
    seed_spec = importlib.util.spec_from_file_location(
        "seed_data", os.path.join(ROOT, "database", "seed", "seed_data.py")
    )
    seed_mod = importlib.util.module_from_spec(seed_spec)
    assert seed_spec and seed_spec.loader
    seed_spec.loader.exec_module(seed_mod)
    seed_mod.seed_database()

    auth_app = _load_service_app("auth-service")
    auth_client = TestClient(auth_app)
    assert auth_client.get("/health").status_code == 200

    login_res = auth_client.post(
        "/auth/login",
        json={"email": "admin@cloudblitz.io", "password": "Admin@123"},
    )
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Service 2: Resource Collector
    res_client = TestClient(_load_service_app("resource-collector"))
    assert res_client.get("/health").status_code == 200
    list_res = res_client.get("/resources", headers=headers)
    assert list_res.status_code == 200
    assert list_res.json()["total"] >= 10

    # Service 3: Cost Analysis
    cost_client = TestClient(_load_service_app("cost-analysis"))
    summary = cost_client.get("/costs/summary", headers=headers)
    assert summary.status_code == 200
    assert summary.json()["total_estimated_monthly_cost"] > 0

    # Service 4: AI Intelligence (rule-based fallback)
    ai_client = TestClient(_load_service_app("ai-intelligence"))
    assert ai_client.get("/health").status_code == 200
    assistant = ai_client.post(
        "/ai/assistant",
        json={"question": "Which resources are idle?"},
        headers=headers,
    )
    assert assistant.status_code == 200
    assert assistant.json()["engine_used"] == "rule_based_fallback"

    # Service 5: Monitoring & Alerts
    mon_client = TestClient(_load_service_app("monitoring-alerts"))
    assert mon_client.get("/alerts", headers=headers).status_code == 200

    # Service 6: Reporting & CSV Export
    rep_client = TestClient(_load_service_app("reporting-service"))
    csv_res = rep_client.get("/reports/export/csv", headers=headers)
    assert csv_res.status_code == 200
    assert "resource_uid" in csv_res.text

    # RBAC check: viewer role cannot create resources (403)
    viewer_token = create_access_token("99", "viewer", "Student Viewer")
    viewer_headers = {"Authorization": f"Bearer {viewer_token}"}
    denied = res_client.post(
        "/resources",
        headers=viewer_headers,
        json={"resource_uid": "i-denied-01", "name": "should-fail"},
    )
    assert denied.status_code == 403

    # AI analysis deduplication check: second run creates 0 duplicate open items
    first_run = ai_client.post("/ai/analyze", headers=headers)
    assert first_run.status_code == 200
    second_run = ai_client.post("/ai/analyze", headers=headers)
    assert second_run.status_code == 200
    assert second_run.json()["new_recommendations"] == 0
