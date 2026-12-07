import pytest

from app.main import app as flask_app


@pytest.fixture()
def client():
    flask_app.config.update(TESTING=True)
    with flask_app.test_client() as c:
        yield c


def test_index_returns_service_info(client):
    resp = client.get("/")
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["service"] == "devops-lab"
    assert body["status"] == "ok"


def test_healthz(client):
    resp = client.get("/healthz")
    assert resp.status_code == 200
    assert resp.get_json() == {"status": "ok"}


def test_metrics_exposes_counters_and_histogram(client):
    client.get("/healthz")
    resp = client.get("/metrics")
    assert resp.status_code == 200
    text = resp.get_data(as_text=True)
    assert "http_requests_total" in text
    assert 'endpoint="/healthz"' in text
    assert "http_request_duration_seconds_bucket" in text


def test_metrics_endpoint_is_not_self_counted(client):
    client.get("/metrics")
    text = client.get("/metrics").get_data(as_text=True)
    assert 'endpoint="/metrics"' not in text


def test_simulate_error_disabled_by_default(client, monkeypatch):
    monkeypatch.delenv("ENABLE_FAULT_INJECTION", raising=False)
    assert client.get("/api/simulate-error").status_code == 404


def test_simulate_error_enabled_returns_500_and_is_counted(client, monkeypatch):
    monkeypatch.setenv("ENABLE_FAULT_INJECTION", "true")
    resp = client.get("/api/simulate-error")
    assert resp.status_code == 500
    assert 'status="500"' in client.get("/metrics").get_data(as_text=True)


def test_unknown_route_is_labeled_unmatched(client):
    client.get("/no-existe")
    text = client.get("/metrics").get_data(as_text=True)
    assert 'endpoint="unmatched"' in text
