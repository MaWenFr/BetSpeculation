from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
import logging
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.config import get_settings
from app.data_sources import fetch_historical_csv, fetch_upcoming_matches
from app.features import build_live_features
from app.model import ModelService

settings = get_settings()

logger = logging.getLogger("sportsbet")
if not logger.handlers:
    handler = logging.StreamHandler()

    class JsonLogFormatter(logging.Formatter):
        def format(self, record: logging.LogRecord) -> str:
            payload = {
                "level": record.levelname,
                "logger": record.name,
                "message": record.getMessage(),
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
            if hasattr(record, "context"):
                payload["context"] = record.context
            return json.dumps(payload)

    handler.setFormatter(JsonLogFormatter())
    logger.addHandler(handler)
logger.setLevel(logging.INFO)

app = FastAPI(title="Sports Betting MVP")
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")
model_service = ModelService(Path(settings.model_path))
cache: dict[str, Any] = {"expires_at": datetime.min.replace(tzinfo=timezone.utc), "payload": None}
historical_cache: dict[str, Any] = {"expires_at": datetime.min.replace(tzinfo=timezone.utc), "df": None}


@app.on_event("startup")
def startup_event() -> None:
    loaded = model_service.load()
    logger.info("Application startup complete", extra={"context": {"model_loaded": loaded}})


async def get_historical_df():
    now = datetime.now(timezone.utc)
    if historical_cache["df"] is not None and historical_cache["expires_at"] > now:
        return historical_cache["df"]

    df = await fetch_historical_csv(settings.historical_csv_url)
    historical_cache["df"] = df
    historical_cache["expires_at"] = now + timedelta(hours=6)
    return df


async def ensure_model_trained() -> None:
    if model_service.is_trained():
        return
    history_df = await get_historical_df()
    model_service.train(history_df)


async def build_predictions(competition: str) -> dict[str, Any]:
    await ensure_model_trained()
    history_df = await get_historical_df()
    matches = await fetch_upcoming_matches(settings.football_data_api_key, competition)

    predictions = []
    for match in matches:
        features = build_live_features(history_df, match["home_team"], match["away_team"])
        prob = model_service.predict_over25_probability(features)
        predictions.append(
            {
                **match,
                "market": "OVER_2_5",
                "probability": round(prob, 4),
                "confidence_label": (
                    "HIGH" if prob >= 0.62 else "MEDIUM" if prob >= 0.52 else "LOW"
                ),
                "features": features,
            }
        )

    return {
        "competition": competition,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "model_metrics": model_service.metrics,
        "predictions": predictions,
    }


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(
        request,
        "index.html",
        {"request": request, "default_competition": settings.default_competition},
    )


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/predictions")
async def predictions(competition: str = Query(default=settings.default_competition)) -> JSONResponse:
    competition = competition.strip().upper()
    if not competition.isalnum() or len(competition) > 6:
        raise HTTPException(status_code=422, detail="Invalid competition code.")

    now = datetime.now(timezone.utc)
    if cache["payload"] is not None and cache["expires_at"] > now and cache["payload"].get("competition") == competition:
        logger.info("Returning cached predictions", extra={"context": {"competition": competition}})
        return JSONResponse(cache["payload"])

    try:
        payload = await build_predictions(competition)
    except ValueError as exc:
        logger.warning(
            "Prediction request failed due to validation error",
            extra={"context": {"competition": competition, "error": str(exc)}},
        )
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception(
            "Prediction request failed unexpectedly",
            extra={"context": {"competition": competition, "error": str(exc)}},
        )
        raise HTTPException(status_code=500, detail="Could not build predictions at this time.") from exc

    cache["payload"] = payload
    cache["expires_at"] = now + timedelta(seconds=settings.cache_ttl_seconds)
    logger.info(
        "Predictions generated",
        extra={"context": {"competition": competition, "count": len(payload.get("predictions", []))}},
    )
    return JSONResponse(payload)


@app.post("/api/train")
async def train_model() -> dict[str, Any]:
    history_df = await get_historical_df()
    metrics = model_service.train(history_df)
    cache["expires_at"] = datetime.min.replace(tzinfo=timezone.utc)
    logger.info("Model trained", extra={"context": {"metrics": metrics}})
    return {"status": "trained", "metrics": metrics}
