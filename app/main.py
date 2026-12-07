"""Aplicación web mínima del laboratorio CI/CD + monitoreo (Actividad 1)."""

import os
import time

from flask import Flask, Response, g, jsonify, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

APP_VERSION = os.getenv("APP_VERSION", "0.1.0")

REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total de peticiones HTTP",
    ["method", "endpoint", "status"],
)
REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "Latencia de peticiones HTTP en segundos",
    ["method", "endpoint"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0),
)

app = Flask(__name__)


def _fault_injection_enabled() -> bool:
    """Permite provocar errores 5xx para probar alertas. Desactivado por defecto."""
    return os.getenv("ENABLE_FAULT_INJECTION", "false").lower() == "true"


@app.before_request
def _start_timer() -> None:
    g.start_time = time.perf_counter()


@app.after_request
def _record_metrics(response: Response) -> Response:
    if request.path == "/metrics":
        return response
    # Se usa la plantilla de ruta (no la URL real) para evitar cardinalidad infinita.
    endpoint = request.url_rule.rule if request.url_rule else "unmatched"
    elapsed = time.perf_counter() - g.get("start_time", time.perf_counter())
    REQUEST_LATENCY.labels(request.method, endpoint).observe(elapsed)
    REQUEST_COUNT.labels(request.method, endpoint, str(response.status_code)).inc()
    return response


@app.get("/")
def index():
    return jsonify(service="devops-lab", version=APP_VERSION, status="ok")


@app.get("/healthz")
def healthz():
    return jsonify(status="ok")


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


@app.get("/api/simulate-error")
def simulate_error():
    if not _fault_injection_enabled():
        return jsonify(error="not found"), 404
    return jsonify(error="simulated failure"), 500
