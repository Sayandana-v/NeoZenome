from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    res = client.get("/healthz")
    assert res.status_code == 200
    assert res.json()["service"] == "ai-services"


def test_readiness_reports_not_configured_llm_and_db_honestly(monkeypatch):
    from app.core.config import Settings

    monkeypatch.setattr(
        "app.main.settings",
        Settings(
            environment="development",
            kg_canonical_database_url="",
            research_llm_base_url=None,
            research_llm_model=None,
            research_llm_api_key=None,
        ),
    )

    res = client.get("/readyz")
    assert res.status_code == 200
    body = res.json()
    assert body["ready"] is True
    assert body["dependencies"]["research_llm"]["status"] == "NOT_CONFIGURED"
    assert body["dependencies"]["canonical_database"]["status"] == "not_configured"


def test_readiness_returns_503_in_production_without_canonical_db(monkeypatch):
    from app.core.config import Settings

    monkeypatch.setattr(
        "app.main.settings",
        Settings(
            environment="production",
            kg_canonical_database_url="",
            research_llm_base_url=None,
            research_llm_model=None,
        ),
    )

    res = client.get("/readyz")
    assert res.status_code == 503
    body = res.json()
    assert body["ready"] is False
    assert body["status"] == "not_ready"
