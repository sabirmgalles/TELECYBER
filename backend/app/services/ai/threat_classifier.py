"""
Traffic threat classifier. In production, swap the heuristic scorer below for
a trained RandomForest / XGBoost model (see /notebooks for training pipeline
using labeled NetFlow + IDS data). The interface stays the same so the API
layer doesn't need to change when the model is upgraded.
"""
from __future__ import annotations

from dataclasses import dataclass

LABELS = ["Normal", "DDoS", "Brute Force", "Port Scan", "Botnet", "Web Attack"]


@dataclass
class TrafficFeatures:
    packets_per_second: float
    unique_source_ips: int
    failed_auth_attempts: int
    distinct_ports_hit: int
    payload_entropy: float  # 0-1, higher = more likely encrypted/obfuscated C2 traffic


def classify_traffic(features: TrafficFeatures) -> dict:
    """Heuristic scorer standing in for a trained classifier. Returns the same
    shape (label, confidence, risk) the ML model will return once trained."""
    scores = {label: 0.05 for label in LABELS}  # base prior

    if features.packets_per_second > 5000 and features.unique_source_ips > 200:
        scores["DDoS"] += 0.7
    if features.failed_auth_attempts > 20:
        scores["Brute Force"] += 0.65
    if features.distinct_ports_hit > 15:
        scores["Port Scan"] += 0.6
    if features.payload_entropy > 0.85 and features.unique_source_ips > 50:
        scores["Botnet"] += 0.5
    if features.packets_per_second < 200 and features.failed_auth_attempts < 3 and features.distinct_ports_hit < 4:
        scores["Normal"] += 0.6

    total = sum(scores.values())
    normalized = {k: v / total for k, v in scores.items()}
    label = max(normalized, key=normalized.get)
    confidence = round(normalized[label] * 100, 1)
    risk = "CRITICAL" if label != "Normal" and confidence > 90 else \
           "HIGH" if label != "Normal" and confidence > 75 else \
           "MEDIUM" if label != "Normal" else "LOW"

    return {"prediction": label, "confidence": confidence, "risk": risk}
