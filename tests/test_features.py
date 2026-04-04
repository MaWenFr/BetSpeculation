import pandas as pd

from app.features import build_live_features, normalize_team_name


def test_normalize_team_name_aliases() -> None:
    assert normalize_team_name("Man Utd") == "manchester united"
    assert normalize_team_name("Tottenham FC") == "tottenham hotspur"


def test_build_live_features_uses_normalized_team_names() -> None:
    history = pd.DataFrame(
        [
            {
                "Date": "01/01/2026",
                "HomeTeam": "Manchester United",
                "AwayTeam": "Chelsea",
                "FTHG": 2,
                "FTAG": 1,
            },
            {
                "Date": "08/01/2026",
                "HomeTeam": "Liverpool",
                "AwayTeam": "Manchester United",
                "FTHG": 1,
                "FTAG": 2,
            },
        ]
    )

    features = build_live_features(history, "Man Utd", "Chelsea FC")

    assert features["home_scored_avg_5"] == 2.0
    assert features["away_conceded_avg_5"] == 2.0
