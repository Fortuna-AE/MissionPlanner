from __future__ import annotations
import os
import time
import math
from pymavlink import mavutil

TARGET_HOST = os.getenv("TARGET_HOST", "127.0.0.1")
TARGET_PORT = int(os.getenv("TARGET_PORT", "14550"))
RATE_HZ = float(os.getenv("RATE_HZ", "10"))

def main():
    master = mavutil.mavlink_connection(f"udpout:{TARGET_HOST}:{TARGET_PORT}")
    mav = master.mav

    sysid = 1
    compid = 1
    master.mav.srcSystem = sysid
    master.mav.srcComponent = compid

    t0 = time.time()
    dt = 1.0 / max(1.0, RATE_HZ)

    while True:
        t = time.time() - t0

        # HEARTBEAT
        mav.heartbeat_send(
            mavutil.mavlink.MAV_TYPE_QUADROTOR,
            mavutil.mavlink.MAV_AUTOPILOT_ARDUPILOTMEGA,
            0,  # base_mode
            0,  # custom_mode
            mavutil.mavlink.MAV_STATE_ACTIVE,
        )

        # SYS_STATUS (battery)
        # voltage_battery: mV, battery_remaining: %
        vb_mv = int(12000 - 300 * math.sin(t * 0.2))
        br_pct = int(80 - 5 * math.sin(t * 0.1))
        mav.sys_status_send(
            0, 0, 0, 0, 0, 0,
            vb_mv,
            0,  # current_battery (cA) unknown
            br_pct,
            0,0,0,0,0,0
        )

        # GLOBAL_POSITION_INT
        lat = int((35.0 + 0.0001 * math.sin(t * 0.1)) * 1e7)
        lon = int((135.0 + 0.0001 * math.cos(t * 0.1)) * 1e7)
        alt_mm = int(100000 + 1000 * math.sin(t * 0.3))  # 100m +/-1m
        mav.global_position_int_send(
            int(t * 1000),
            lat, lon, alt_mm, alt_mm,
            0, 0, 0, 0
        )

        time.sleep(dt)

if __name__ == "__main__":
    main()
