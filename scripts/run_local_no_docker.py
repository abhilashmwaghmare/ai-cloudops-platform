"""Start the API Gateway + all 6 FastAPI microservices locally without Docker.

Uses SQLite (local_dev.db) so students can run and test immediately even if
Docker Desktop or PostgreSQL is not running. Press Ctrl+C to stop all services.
"""
import os
import signal
import subprocess
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BACKEND = os.path.join(ROOT, "backend")
PYTHON = sys.executable

SERVICES = [
    ("auth-service", 8001),
    ("resource-collector", 8002),
    ("cost-analysis", 8003),
    ("ai-intelligence", 8004),
    ("monitoring-alerts", 8005),
    ("reporting-service", 8006),
    ("api-gateway", 8000),
]


def main() -> None:
    env = os.environ.copy()
    env.setdefault("DATABASE_URL", f"sqlite:///{os.path.join(ROOT, 'local_dev.db')}")
    env["PYTHONPATH"] = BACKEND
    env.setdefault("JWT_SECRET_KEY", "dev-only-secret-change-in-production-cloudblitz-2026")
    env.setdefault("AUTH_SERVICE_URL", "http://127.0.0.1:8001")
    env.setdefault("RESOURCE_COLLECTOR_URL", "http://127.0.0.1:8002")
    env.setdefault("COST_ANALYSIS_URL", "http://127.0.0.1:8003")
    env.setdefault("AI_INTELLIGENCE_URL", "http://127.0.0.1:8004")
    env.setdefault("MONITORING_ALERTS_URL", "http://127.0.0.1:8005")
    env.setdefault("REPORTING_SERVICE_URL", "http://127.0.0.1:8006")
    env.setdefault("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000")

    print("Seeding local SQLite database (local_dev.db)...")
    subprocess.run([PYTHON, os.path.join(ROOT, "database", "seed", "seed_data.py")], env=env, check=True)

    procs: list[tuple[str, subprocess.Popen]] = []
    try:
        for name, port in SERVICES:
            print(f"Starting {name} on http://127.0.0.1:{port} ...")
            p = subprocess.Popen(
                [
                    PYTHON,
                    "-m",
                    "uvicorn",
                    "main:app",
                    "--host",
                    "127.0.0.1",
                    "--port",
                    str(port),
                ],
                cwd=os.path.join(BACKEND, name),
                env=env,
            )
            procs.append((name, p))
        print("\nAll 7 backend processes running! API Gateway: http://localhost:8000/health")
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping all backend services...")
    finally:
        for name, p in procs:
            if p.poll() is None:
                p.send_signal(signal.SIGTERM if os.name != "nt" else signal.CTRL_BREAK_EVENT)
                p.terminate()


if __name__ == "__main__":
    main()
