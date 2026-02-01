const endpointEl = document.getElementById("endpoint");
const rawEl = document.getElementById("raw");

const connectedEl = document.getElementById("connected");
const idsEl = document.getElementById("ids");
const batEl = document.getElementById("bat");
const posEl = document.getElementById("pos");
const altEl = document.getElementById("alt");

const wsUrl = window.env?.wsUrl || "ws://localhost:8001/ws";
endpointEl.textContent = `WS: ${wsUrl}`;

const ws = new WebSocket(wsUrl);

ws.onmessage = (ev) => {
  const s = JSON.parse(ev.data);
  rawEl.textContent = JSON.stringify(s, null, 2);

  connectedEl.textContent = String(s.connected);
  idsEl.textContent = `${s.system_id ?? "-"} / ${s.component_id ?? "-"}`;

  const bv = s.battery_voltage_v;
  const br = s.battery_remaining_pct;
  batEl.textContent = `${bv != null ? bv.toFixed(2) + "V" : "-"} / ${br != null ? br + "%" : "-"}`;

  if (s.lat != null && s.lon != null) {
    posEl.textContent = `${(s.lat / 1e7).toFixed(7)}, ${(s.lon / 1e7).toFixed(7)}`;
  } else {
    posEl.textContent = "-";
  }

  if (s.alt_mm != null) {
    altEl.textContent = `${(s.alt_mm / 1000).toFixed(1)} m`;
  } else {
    altEl.textContent = "-";
  }
};

ws.onopen = () => console.log("WS open");
ws.onerror = (e) => console.error("WS error", e);
ws.onclose = () => console.log("WS close");
