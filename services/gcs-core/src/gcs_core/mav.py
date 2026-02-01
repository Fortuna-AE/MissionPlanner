from __future__ import annotations
import os
import time
import threading
from typing import Optional

from pymavlink import mavutil

from .state import StateStore

class MavLinkWorker:
    def __init__(self, store: StateStore, endpoint: str) -> None:
        self.store = store
        self.endpoint = endpoint
        self._stop = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._master = None

    def start(self) -> None:
        if self._thread:
            return
        self._thread = threading.Thread(target=self._run, name="mavlink-worker", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()

    def _run(self) -> None:
        # endpoint examples:
        #   udp:0.0.0.0:14550   (listen)
        #   udp:127.0.0.1:14550 (connect)
        self._master = mavutil.mavlink_connection(self.endpoint, autoreconnect=True)
        self.store.update({"connected": False})

        # heartbeat待ち（来なくてもループ継続）
        hb = None
        t0 = time.time()
        while not self._stop.is_set() and hb is None and (time.time() - t0) < 10:
            hb = self._master.recv_match(type="HEARTBEAT", blocking=False)
            time.sleep(0.05)

        if hb is not None:
            self.store.update({
                "connected": True,
                "system_id": self._master.target_system,
                "component_id": self._master.target_component,
            })

        # main loop
        while not self._stop.is_set():
            msg = self._master.recv_match(blocking=False)
            if msg is None:
                time.sleep(0.002)
                continue

            mtype = msg.get_type()
            if mtype == "HEARTBEAT":
                self.store.update({
                    "connected": True,
                    "heartbeat_type": int(getattr(msg, "type", 0)),
                    "base_mode": int(getattr(msg, "base_mode", 0)),
                    "custom_mode": int(getattr(msg, "custom_mode", 0)),
                    "system_status": int(getattr(msg, "system_status", 0)),
                    "system_id": int(getattr(msg, "_header").srcSystem),
                    "component_id": int(getattr(msg, "_header").srcComponent),
                })
            elif mtype == "SYS_STATUS":
                # voltage_battery: mV / battery_remaining: %
                vb = getattr(msg, "voltage_battery", None)
                br = getattr(msg, "battery_remaining", None)
                patch = {}
                if vb is not None and vb != 65535:
                    patch["battery_voltage_v"] = float(vb) / 1000.0
                if br is not None and br != -1:
                    patch["battery_remaining_pct"] = int(br)
                if patch:
                    self.store.update(patch)
            elif mtype == "GLOBAL_POSITION_INT":
                self.store.update({
                    "lat": int(getattr(msg, "lat", 0)),
                    "lon": int(getattr(msg, "lon", 0)),
                    "alt_mm": int(getattr(msg, "alt", 0)),
                })
