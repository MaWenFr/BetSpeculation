from __future__ import annotations

from collections import defaultdict, deque
from typing import Any

import numpy as np
import pandas as pd


REQUIRED_COLUMNS = ["Date", "HomeTeam", "AwayTeam", "FTHG", "FTAG"]


def normalize_historical(df: pd.DataFrame) -> pd.DataFrame:
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns in historical CSV: {missing}")

    out = df.copy()
    out["Date"] = pd.to_datetime(out["Date"], dayfirst=True, errors="coerce")
    out = out.dropna(subset=["Date", "HomeTeam", "AwayTeam", "FTHG", "FTAG"])
    out["total_goals"] = out["FTHG"] + out["FTAG"]
    out["over25"] = (out["total_goals"] > 2.5).astype(int)
    return out.sort_values("Date").reset_index(drop=True)


def build_training_frame(df: pd.DataFrame) -> pd.DataFrame:
    df = normalize_historical(df)

    team_stats: dict[str, dict[str, deque[float]]] = defaultdict(
        lambda: {
            "goals_for": deque(maxlen=5),
            "goals_against": deque(maxlen=5),
            "totals": deque(maxlen=5),
        }
    )

    rows: list[dict[str, Any]] = []

    for _, row in df.iterrows():
        home = row["HomeTeam"]
        away = row["AwayTeam"]

        h = team_stats[home]
        a = team_stats[away]

        rows.append(
            {
                "home_scored_avg_5": np.mean(h["goals_for"]) if h["goals_for"] else 1.4,
                "home_conceded_avg_5": np.mean(h["goals_against"]) if h["goals_against"] else 1.2,
                "home_total_avg_5": np.mean(h["totals"]) if h["totals"] else 2.6,
                "away_scored_avg_5": np.mean(a["goals_for"]) if a["goals_for"] else 1.2,
                "away_conceded_avg_5": np.mean(a["goals_against"]) if a["goals_against"] else 1.4,
                "away_total_avg_5": np.mean(a["totals"]) if a["totals"] else 2.6,
                "target": row["over25"],
                "Date": row["Date"],
                "HomeTeam": home,
                "AwayTeam": away,
            }
        )

        home_goals = float(row["FTHG"])
        away_goals = float(row["FTAG"])
        total_goals = home_goals + away_goals

        h["goals_for"].append(home_goals)
        h["goals_against"].append(away_goals)
        h["totals"].append(total_goals)

        a["goals_for"].append(away_goals)
        a["goals_against"].append(home_goals)
        a["totals"].append(total_goals)

    return pd.DataFrame(rows)


def build_live_features(history_df: pd.DataFrame, home_team: str, away_team: str) -> dict[str, float]:
    hist = normalize_historical(history_df)

    def last_n(team: str, n: int = 5) -> pd.DataFrame:
        team_games = hist[(hist["HomeTeam"] == team) | (hist["AwayTeam"] == team)].tail(n)
        return team_games

    def team_stats(team: str) -> tuple[float, float, float]:
        games = last_n(team)
        if games.empty:
            return 1.3, 1.3, 2.6

        scored = []
        conceded = []
        totals = []
        for _, row in games.iterrows():
            if row["HomeTeam"] == team:
                gf = row["FTHG"]
                ga = row["FTAG"]
            else:
                gf = row["FTAG"]
                ga = row["FTHG"]
            scored.append(float(gf))
            conceded.append(float(ga))
            totals.append(float(gf) + float(ga))
        return float(np.mean(scored)), float(np.mean(conceded)), float(np.mean(totals))

    home_scored, home_conceded, home_total = team_stats(home_team)
    away_scored, away_conceded, away_total = team_stats(away_team)

    return {
        "home_scored_avg_5": home_scored,
        "home_conceded_avg_5": home_conceded,
        "home_total_avg_5": home_total,
        "away_scored_avg_5": away_scored,
        "away_conceded_avg_5": away_conceded,
        "away_total_avg_5": away_total,
    }


FEATURE_COLUMNS = [
    "home_scored_avg_5",
    "home_conceded_avg_5",
    "home_total_avg_5",
    "away_scored_avg_5",
    "away_conceded_avg_5",
    "away_total_avg_5",
]
