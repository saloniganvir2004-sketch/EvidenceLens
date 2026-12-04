import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "indexer"))

import api


def test_health_endpoint():
    response = api.app.test_client().get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_empty_claim():
    response = api.app.test_client().post(
        "/check-claim",
        json={"claim": ""}
    )
    assert response.status_code == 400


def test_successful_claim(monkeypatch):
    monkeypatch.setattr(
        api,
        "evaluate_claim",
        lambda claim: {
            "status": "contradicted",
            "confidence": 0.9,
            "match": {"verdict": "false"}
        }
    )

    response = api.app.test_client().post(
        "/check-claim",
        json={"claim": "Test claim"}
    )

    assert response.status_code == 200
    assert response.get_json()["status"] == "contradicted"


def test_backend_error(monkeypatch):
    def raise_error(claim):
        raise RuntimeError("Test error")

    monkeypatch.setattr(api, "evaluate_claim", raise_error)

    response = api.app.test_client().post(
        "/check-claim",
        json={"claim": "Test claim"}
    )

    assert response.status_code == 500
    assert response.get_json()["status"] == "server_error"
