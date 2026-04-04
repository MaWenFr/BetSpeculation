from __future__ import annotations

from pathlib import Path
from typing import Any

import joblib
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from app.features import FEATURE_COLUMNS, build_training_frame


class ModelService:
    def __init__(self, model_path: Path):
        self.model_path = model_path
        self.pipeline: Pipeline | None = None
        self.metrics: dict[str, float] = {}

    def is_trained(self) -> bool:
        return self.pipeline is not None

    def load(self) -> bool:
        if not self.model_path.exists():
            return False
        payload = joblib.load(self.model_path)
        self.pipeline = payload["model"]
        self.metrics = payload.get("metrics", {})
        return True

    def train(self, historical_df: pd.DataFrame) -> dict[str, float]:
        frame = build_training_frame(historical_df)
        if len(frame) < 60:
            raise ValueError("Not enough historical matches to train the model.")

        X = frame[FEATURE_COLUMNS]
        y = frame["target"]

        split_index = max(int(len(frame) * 0.8), 1)
        X_train, X_test = X.iloc[:split_index], X.iloc[split_index:]
        y_train, y_test = y.iloc[:split_index], y.iloc[split_index:]

        base_model = Pipeline(
            steps=[
                ("scaler", StandardScaler()),
                ("clf", LogisticRegression(max_iter=1000, class_weight="balanced")),
            ]
        )

        calibrated = CalibratedClassifierCV(estimator=base_model, method="sigmoid", cv=3)
        calibrated.fit(X_train, y_train)
        probs = calibrated.predict_proba(X_test)[:, 1]

        self.pipeline = calibrated
        self.metrics = {
            "log_loss": float(log_loss(y_test, probs, labels=[0, 1])),
            "brier_score": float(brier_score_loss(y_test, probs)),
            "train_rows": float(len(X_train)),
            "test_rows": float(len(X_test)),
        }

        self.model_path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump({"model": self.pipeline, "metrics": self.metrics}, self.model_path)
        return self.metrics

    def predict_over25_probability(self, features: dict[str, Any]) -> float:
        if not self.pipeline:
            raise RuntimeError("Model is not loaded")
        X = pd.DataFrame([features])[FEATURE_COLUMNS]
        prob = float(self.pipeline.predict_proba(X)[0][1])
        return prob
