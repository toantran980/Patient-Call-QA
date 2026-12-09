from fastapi.testclient import TestClient

from app.dashboard import app


client = TestClient(app)


def test_health_reports_collected_calls():
    response = client.get("/api/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["call_count"] >= 10
    assert payload["ogg_count"] >= 10


def test_calls_endpoint_returns_artifacts():
    response = client.get("/api/calls")
    assert response.status_code == 200
    calls = response.json()
    assert calls
    assert all(call["call_id"] for call in calls)
    assert all(call["audio_files"] for call in calls)
    assert all("duration_seconds" in call for call in calls)


def test_latest_report_endpoint():
    response = client.get("/api/reports/latest")
    assert response.status_code == 200
    assert response.json()
