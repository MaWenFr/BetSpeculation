from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient

from app import main


def test_predictions_endpoint_success(monkeypatch) -> None:
    async def fake_build_predictions(competition: str):
        return {
            "competition": competition,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "model_metrics": {"log_loss": 0.6, "brier_score": 0.2, "train_rows": 10, "test_rows": 5},
            "predictions": [],
        }

    main.cache["payload"] = None
    main.cache["expires_at"] = datetime.min.replace(tzinfo=timezone.utc)
    monkeypatch.setattr(main, "build_predictions", fake_build_predictions)
    client = TestClient(main.app)

    response = client.get("/api/predictions?competition=PL")

    assert response.status_code == 200
    body = response.json()
    assert body["competition"] == "PL"
    assert "generated_at" in body


def test_predictions_endpoint_validation_error() -> None:
    client = TestClient(main.app)
    response = client.get("/api/predictions?competition=PL!!!")
    assert response.status_code == 422


def test_predictions_endpoint_uses_cache() -> None:
    now = datetime.now(timezone.utc)
    cached_payload = {
        "competition": "PL",
        "generated_at": now.isoformat(),
        "model_metrics": {},
        "predictions": [{"id": 1}],
    }
    main.cache["payload"] = cached_payload
    main.cache["expires_at"] = now + timedelta(seconds=120)

    client = TestClient(main.app)
    response = client.get("/api/predictions?competition=PL")

    assert response.status_code == 200
    assert response.json()["predictions"] == [{"id": 1}]
