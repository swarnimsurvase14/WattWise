// Single integration point for the backend. Real fetch() calls to the
// FastAPI service in backend/ (which itself proxies forecast/anomaly
// calls on to the ml/ service — see backend/README.md).
//
// Set VITE_API_URL in a .env file if the backend runs somewhere other
// than http://localhost:8000 (see frontend/.env.example).
const BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";

async function request(path, options) {
  const res = await fetch(`${BASE}${path}`, options);
  if (!res.ok) {
    let detail = `${path} failed (${res.status})`;
    try {
      const body = await res.json();
      if (body?.detail) detail = typeof body.detail === "string" ? body.detail : JSON.stringify(body.detail);
    } catch {
      /* non-JSON error body, keep the generic message */
    }
    throw new Error(detail);
  }
  if (res.status === 204) return null;
  return res.json();
}

const asJson = (body) => ({
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify(body),
});

// --- Appliances --------------------------------------------------------

export async function fetchAppliances() {
  return request("/api/appliances");
}

export async function createAppliance(appliance) {
  return request("/api/appliances", asJson(appliance));
}

export async function updateAppliance(id, patch) {
  return request(`/api/appliances/${id}`, { ...asJson(patch), method: "PUT" });
}

export async function deleteAppliance(id) {
  return request(`/api/appliances/${id}`, { method: "DELETE" });
}

export async function resetAppliances() {
  return request("/api/appliances/reset", { method: "POST" });
}

// --- Bill / history ------------------------------------------------------

export async function fetchHistory() {
  return request("/api/history");
}

export async function fetchBillEstimate() {
  return request("/api/bill/estimate");
}

// --- Forecast / anomalies (proxied by the backend to ml/) --------------

export async function fetchForecast(horizon = 3) {
  return request(`/api/forecast?horizon=${horizon}`);
}

export async function fetchAnomalies() {
  return request("/api/usage/anomalies");
}

// --- Copilot / bill OCR (still placeholder logic server-side) ----------

export async function askCopilot(question) {
  const { answer } = await request("/api/copilot", asJson({ question }));
  return answer;
}

export async function extractBill(file) {
  const form = new FormData();
  form.append("file", file);
  return request("/api/bill/extract", { method: "POST", body: form });
}
