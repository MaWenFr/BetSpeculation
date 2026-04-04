from __future__ import annotations

from datetime import datetime
from io import StringIO
from typing import Any

import httpx
import pandas as pd

BASE_URL = "https://api.football-data.org/v4"


async def fetch_upcoming_matches(api_key: str, competition: str) -> list[dict[str, Any]]:
    headers = {"X-Auth-Token": api_key} if api_key else {}
    url = f"{BASE_URL}/competitions/{competition}/matches"
    params = {"status": "SCHEDULED", "limit": 20}

    async with httpx.AsyncClient(timeout=20) as client:
        try:
            response = await client.get(url, headers=headers, params=params)
            response.raise_for_status()
            payload = response.json()
        except httpx.HTTPError as exc:
            raise RuntimeError(f"Failed to fetch upcoming matches for {competition}: {exc}") from exc

    matches = []
    for item in payload.get("matches", [])[:20]:
        utc_date = datetime.fromisoformat(item["utcDate"].replace("Z", "+00:00"))
        matches.append(
            {
                "id": item["id"],
                "utc_date": utc_date.isoformat(),
                "competition": payload.get("competition", {}).get("code", competition),
                "home_team": item["homeTeam"]["name"],
                "away_team": item["awayTeam"]["name"],
                "matchday": item.get("matchday"),
            }
        )
    return matches


async def fetch_historical_csv(csv_url: str) -> pd.DataFrame:
    async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
        try:
            response = await client.get(csv_url)
            response.raise_for_status()
        except httpx.HTTPError as exc:
            raise RuntimeError(f"Failed to fetch historical CSV from {csv_url}: {exc}") from exc

    try:
        df = pd.read_csv(StringIO(response.text))
    except pd.errors.ParserError as exc:
        raise RuntimeError(f"Historical CSV parsing failed for {csv_url}: {exc}") from exc
    return df
