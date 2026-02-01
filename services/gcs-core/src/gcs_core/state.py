from __future__ import annotations
import threading
import time
from dataclasses import dataclass, asdict
from typing import Any, Dict

@dataclass
class VehicleState:
    ts: float = 0.0
    connected: bool = False
    system_id: int | None = None
    component_id: int | None = None

    # Examples (fakerが送るやつ)
    heartbeat_type: int | None = None
    base_mode: int | None = None
    custom_mode: int | None = None
    system_status: int | None = None

    battery_voltage_v: float | None = None
    battery_remaining_pct: int | None = None

    lat: int | None = None          # MAVLinkは 1e7 スケール
    lon: int | None = None
    alt_mm: int | None = None

class StateStore:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._state = VehicleState()

    def update(self, patch: Dict[str, Any]) -> None:
        with self._lock:
            for k, v in patch.items():
                if hasattr(self._state, k):
                    setattr(self._state, k, v)
            self._state.ts = time.time()

    def snapshot(self) -> Dict[str, Any]:
        with self._lock:
            return asdict(self._state)
