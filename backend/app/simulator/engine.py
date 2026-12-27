"""
Realistic telecom + cybersecurity data simulator.

Used when real operator infrastructure is not connected (demo mode). All rows
produced here are flagged `is_simulated=True` and the frontend must display
the "DEMO / SIMULATION MODE" badge whenever this engine is running — simulated
data must never be presented as real-world measurements (see brief section 13).

Modes: normal | high_traffic | attack | degradation
Start/stop is controlled by an admin-only endpoint (see api/routes/simulator.py,
not included in this scaffold — follow the same pattern as security.py).
"""
from __future__ import annotations

import random
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone

from app.models.security import AttackType, Severity

TUNISIA_BBOX = {"lat_min": 33.0, "lat_max": 37.3, "lon_min": 7.5, "lon_max": 11.6}


@dataclass
class SimulatorState:
    mode: str = "normal"
    running: bool = False
    tick_count: int = 0


class TelecomSimulator:
    MODE_TRAFFIC_MULTIPLIER = {"normal": 1.0, "high_traffic": 2.4, "attack": 1.1, "degradation": 0.6}
    MODE_ATTACK_PROBABILITY = {"normal": 0.03, "high_traffic": 0.05, "attack": 0.55, "degradation": 0.08}
    MODE_LATENCY_PENALTY = {"normal": 0, "high_traffic": 8, "attack": 15, "degradation": 60}

    def __init__(self):
        self.state = SimulatorState()

    def set_mode(self, mode: str) -> None:
        if mode not in self.MODE_TRAFFIC_MULTIPLIER:
            raise ValueError(f"Unknown simulator mode: {mode}")
        self.state.mode = mode

    def start(self) -> None:
        self.state.running = True

    def stop(self) -> None:
        self.state.running = False

    def generate_site(self, index: int) -> dict:
        technologies = ["4G", "5G", "FTTH"]
        return {
            "site_code": f"SITE-{index:04d}",
            "name": f"Site {index:04d} — {random.choice(['Tunis', 'Sfax', 'Sousse', 'Gafsa', 'Bizerte', 'Nabeul'])}",
            "operator": random.choice(["Operator A", "Operator B", "Operator C"]),
            "latitude": round(random.uniform(TUNISIA_BBOX["lat_min"], TUNISIA_BBOX["lat_max"]), 5),
            "longitude": round(random.uniform(TUNISIA_BBOX["lon_min"], TUNISIA_BBOX["lon_max"]), 5),
            "technology": random.choice(technologies),
            "is_simulated": True,
        }

    def generate_cell_metrics(self) -> dict:
        mult = self.MODE_TRAFFIC_MULTIPLIER[self.state.mode]
        latency_penalty = self.MODE_LATENCY_PENALTY[self.state.mode]

        return {
            "rsrp": round(random.uniform(-110, -75), 1),
            "rsrq": round(random.uniform(-18, -6), 1),
            "sinr": round(random.uniform(3, 30), 1),
            "cqi": round(random.uniform(4, 15), 1),
            "traffic_gb": round(random.uniform(20, 400) * mult, 2),
            "connected_users": int(random.uniform(50, 900) * mult),
            "latency_ms": round(random.uniform(8, 35) + latency_penalty, 1),
            "packet_loss_pct": round(random.uniform(0, 1.5) + (latency_penalty / 50), 2),
            "availability_pct": round(max(90, 99.99 - latency_penalty / 10), 2),
            "is_simulated": True,
        }

    def maybe_generate_security_event(self) -> dict | None:
        prob = self.MODE_ATTACK_PROBABILITY[self.state.mode]
        if random.random() > prob:
            return None

        attack_type = random.choice(list(AttackType))
        severity = random.choices(
            list(Severity), weights=[0.35, 0.3, 0.25, 0.10]  # LOW, MEDIUM, HIGH, CRITICAL
        )[0]
        return {
            "id": str(uuid.uuid4()),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "source_ip": self._random_ip(),
            "destination_ip": self._random_ip(private=True),
            "attack_type": attack_type.value,
            "severity": severity.value,
            "confidence_score": round(random.uniform(55, 99), 1),
            "is_simulated": True,
        }

    @staticmethod
    def _random_ip(private: bool = False) -> str:
        if private:
            return f"10.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(1,254)}"
        return f"{random.randint(1,223)}.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(1,254)}"


simulator = TelecomSimulator()
