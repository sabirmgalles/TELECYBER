"""
Anomaly detection over network KPI time series (latency, packet loss, traffic,
connected users). Trains an IsolationForest on recent history and scores the
latest observation. This runs as a scheduled job (see app/workers) and writes
results to the ai_analyses table.
"""
from __future__ import annotations

import numpy as np
from sklearn.ensemble import IsolationForest


class NetworkAnomalyDetector:
    def __init__(self, contamination: float = 0.05, random_state: int = 42):
        self.model = IsolationForest(contamination=contamination, random_state=random_state)
        self._fitted = False

    def fit(self, history: np.ndarray) -> None:
        """history: shape (n_samples, n_features) — e.g. [latency, packet_loss, traffic, users]"""
        self.model.fit(history)
        self._fitted = True

    def score(self, observation: np.ndarray) -> dict:
        """observation: shape (n_features,) — latest reading for one cell/site."""
        if not self._fitted:
            raise RuntimeError("Model must be fit on history before scoring.")

        obs = observation.reshape(1, -1)
        raw_score = self.model.decision_function(obs)[0]   # higher = more normal
        is_outlier = self.model.predict(obs)[0] == -1

        # Normalize raw_score (~[-0.5, 0.5]) into a 0-100 risk score.
        risk_score = float(np.clip((0.5 - raw_score) * 100, 0, 100))

        return {
            "is_anomaly": bool(is_outlier),
            "risk_score": round(risk_score, 1),
            "confidence": round(min(99.0, abs(raw_score) * 180), 1),
        }


def explain_anomaly(observation: dict, feature_names: list[str], baseline: dict) -> str:
    """Produce a short human-readable explanation of which metric deviated most."""
    deviations = {
        f: abs(observation[f] - baseline.get(f, observation[f])) / (baseline.get(f, 1) or 1)
        for f in feature_names
    }
    worst = max(deviations, key=deviations.get)
    return f"Deviation driven primarily by '{worst}', {deviations[worst] * 100:.0f}% off baseline."
