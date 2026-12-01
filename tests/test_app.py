import pytest

from app.main import create_app


@pytest.fixture
def client():
    return create_app().test_client()


def test_index(client):
    res = client.get("/")
    assert res.status_code == 200
    assert "message" in res.get_json()


def test_health(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json() == {"status": "ok"}


def test_info_reports_version(client, monkeypatch):
    monkeypatch.setenv("APP_VERSION", "1.2.3")
    body = client.get("/api/info").get_json()
    assert body["version"] == "1.2.3"
    assert body["uptime_seconds"] >= 0


def test_metrics_exposed(client):
    client.get("/health")
    res = client.get("/metrics")
    assert res.status_code == 200
    assert b"app_requests_total" in res.data
