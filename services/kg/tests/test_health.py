from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    res = client.get("/healthz")
    assert res.status_code == 200
    assert res.json()["service"] == "kg"


def test_readiness_returns_503_when_stores_uninitialized(monkeypatch):
    from app import main as kg_main

    monkeypatch.setattr(kg_main.canonical_store, "pool", None)
    monkeypatch.setattr(kg_main.neo4j_manager, "driver", None)

    res = client.get("/readyz")
    assert res.status_code == 503
    body = res.json()
    assert body["ready"] is False
    assert body["dependencies"]["postgresql"]["status"] == "unavailable"
    assert body["dependencies"]["neo4j"]["status"] == "unavailable"
