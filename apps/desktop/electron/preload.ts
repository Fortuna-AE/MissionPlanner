import { contextBridge } from "electron";

contextBridge.exposeInMainWorld("env", {
  wsUrl: process.env.GCS_WS_URL || "ws://localhost:8001/ws",
  httpUrl: process.env.GCS_HTTP_URL || "http://localhost:8000",
});
