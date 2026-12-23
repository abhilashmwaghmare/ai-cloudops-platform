"""Central FastAPI API Gateway (Port 8000).

Routes frontend traffic to the 6 independent backend microservices,
provides aggregated health status, consistent error handling, and
Prometheus metrics. Not counted as one of the six business microservices.
"""
import httpx
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from common.config import get_settings
from common.metrics import attach_prometheus_metrics

settings = get_settings()

SERVICE_ROUTES: dict[str, str] = {
    "auth": settings.AUTH_SERVICE_URL,
    "users": settings.AUTH_SERVICE_URL,
    "audit-logs": settings.AUTH_SERVICE_URL,
    "resources": settings.RESOURCE_COLLECTOR_URL,
    "collect": settings.RESOURCE_COLLECTOR_URL,
    "metrics": settings.RESOURCE_COLLECTOR_URL,
    "costs": settings.COST_ANALYSIS_URL,
    "ai": settings.AI_INTELLIGENCE_URL,
    "alerts": settings.MONITORING_ALERTS_URL,
    "monitoring": settings.MONITORING_ALERTS_URL,
    "reports": settings.REPORTING_SERVICE_URL,
}

SERVICE_HEALTH_URLS: dict[str, str] = {
    "auth-service": settings.AUTH_SERVICE_URL,
    "resource-collector": settings.RESOURCE_COLLECTOR_URL,
    "cost-analysis": settings.COST_ANALYSIS_URL,
    "ai-intelligence": settings.AI_INTELLIGENCE_URL,
    "monitoring-alerts": settings.MONITORING_ALERTS_URL,
    "reporting-service": settings.REPORTING_SERVICE_URL,
}

app = FastAPI(title="CloudBlitz AI CloudOps API Gateway", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
attach_prometheus_metrics(app, "api-gateway")


@app.get("/health")
async def gateway_health():
    services = {}
    async with httpx.AsyncClient(timeout=5.0) as client:
        for name, base_url in SERVICE_HEALTH_URLS.items():
            try:
                resp = await client.get(f"{base_url}/health")
                services[name] = resp.json() if resp.status_code == 200 else {"status": "degraded"}
            except Exception:
                services[name] = {"status": "unreachable"}
    return {"gateway": "ok", "services": services}


@app.get("/api/v1/system/mode")
async def system_mode():
    return {
        "app_name": settings.APP_NAME,
        "app_mode": settings.APP_MODE,
        "demo_mode": settings.DEMO_MODE,
        "aws_integration_enabled": settings.AWS_INTEGRATION_ENABLED,
        "ai_provider": settings.AI_PROVIDER,
        "ollama_model": settings.OLLAMA_MODEL,
        "thresholds": {
            "cpu": settings.CPU_ALERT_THRESHOLD,
            "memory": settings.MEMORY_ALERT_THRESHOLD,
            "disk": settings.DISK_ALERT_THRESHOLD,
            "idle_cpu": settings.IDLE_CPU_THRESHOLD,
        },
    }


@app.api_route(
    "/api/v1/{service_prefix}/{path:path}",
    methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
)
@app.api_route(
    "/api/v1/{service_prefix}",
    methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
)
async def proxy_request(service_prefix: str, request: Request, path: str = ""):
    target_base = SERVICE_ROUTES.get(service_prefix)
    if not target_base:
        return JSONResponse(
            status_code=404,
            content={"detail": f"Unknown API route prefix: '{service_prefix}'"},
        )

    downstream_path = f"/{service_prefix}/{path}" if path else f"/{service_prefix}"
    url = f"{target_base.rstrip('/')}{downstream_path}"
    if request.url.query:
        url = f"{url}?{request.url.query}"

    headers = {
        k: v
        for k, v in request.headers.items()
        if k.lower() not in {"host", "content-length", "connection"}
    }
    body = await request.body()

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.request(
                method=request.method,
                url=url,
                headers=headers,
                content=body,
            )
    except httpx.ConnectError:
        return JSONResponse(
            status_code=503,
            content={"detail": f"Microservice for '{service_prefix}' is currently unavailable."},
        )
    except httpx.TimeoutException:
        return JSONResponse(
            status_code=504,
            content={"detail": f"Microservice for '{service_prefix}' timed out."},
        )

    excluded = {"content-encoding", "transfer-encoding", "content-length", "connection"}
    resp_headers = {k: v for k, v in resp.headers.items() if k.lower() not in excluded}
    return Response(content=resp.content, status_code=resp.status_code, headers=resp_headers)
