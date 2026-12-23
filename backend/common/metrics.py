"""Lightweight Prometheus metrics instrumentation for FastAPI services."""
import time
from fastapi import FastAPI, Request, Response
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

REQUEST_COUNT = Counter(
    "cloudops_http_requests_total",
    "Total HTTP requests",
    ["service", "method", "endpoint", "status_code"],
)

REQUEST_LATENCY = Histogram(
    "cloudops_http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["service", "method", "endpoint"],
)


def attach_prometheus_metrics(app: FastAPI, service_name: str) -> None:
    @app.middleware("http")
    async def metrics_middleware(request: Request, call_next):
        if request.url.path == "/metrics":
            return await call_next(request)
        start = time.perf_counter()
        response = await call_next(request)
        duration = time.perf_counter() - start
        path = request.url.path
        REQUEST_COUNT.labels(
            service=service_name,
            method=request.method,
            endpoint=path,
            status_code=str(response.status_code),
        ).inc()
        REQUEST_LATENCY.labels(
            service=service_name, method=request.method, endpoint=path
        ).observe(duration)
        return response

    @app.get("/metrics", include_in_schema=False)
    async def metrics_endpoint():
        return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)
