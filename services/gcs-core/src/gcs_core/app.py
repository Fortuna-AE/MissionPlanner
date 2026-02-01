from __future__ import annotations
import os
import asyncio
from fastapi import FastAPI, WebSocket
import uvicorn

from .state import StateStore
from .mav import MavLinkWorker

HTTP_PORT = int(os.getenv("HTTP_PORT", "8000"))
WS_PORT = int(os.getenv("WS_PORT", "8001"))
MAVLINK_ENDPOINT = os.getenv("MAVLINK_ENDPOINT", "udp:0.0.0.0:14550")
WS_PUSH_HZ = float(os.getenv("WS_PUSH_HZ", "10"))

store = StateStore()
worker = MavLinkWorker(store, MAVLINK_ENDPOINT)

app = FastAPI()

@app.get("/health")
def health():
    return {"ok": True, "mavlink_endpoint": MAVLINK_ENDPOINT}

@app.get("/state")
def state():
    return store.snapshot()

@app.on_event("startup")
async def _startup():
    worker.start()

# WS は別ポートで起動する（Electron側の実装を単純にするため）
ws_app = FastAPI()

@ws_app.websocket("/ws")
async def ws(ws: WebSocket):
    await ws.accept()
    interval = 1.0 / max(1.0, WS_PUSH_HZ)
    try:
        while True:
            await ws.send_json(store.snapshot())
            await asyncio.sleep(interval)
    except Exception:
        # client disconnect etc.
        return

def main():
    # HTTP
    config_http = uvicorn.Config(app, host="0.0.0.0", port=HTTP_PORT, log_level="info")
    server_http = uvicorn.Server(config_http)

    # WS
    config_ws = uvicorn.Config(ws_app, host="0.0.0.0", port=WS_PORT, log_level="info")
    server_ws = uvicorn.Server(config_ws)

    async def runner():
        await asyncio.gather(server_http.serve(), server_ws.serve())

    asyncio.run(runner())

if __name__ == "__main__":
    main()
