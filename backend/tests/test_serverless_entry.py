"""The Vercel entrypoint must import cleanly and serve the app."""
from fastapi.testclient import TestClient


def test_serverless_entrypoint_health():
    from api.index import app

    with TestClient(app) as client:
        response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
