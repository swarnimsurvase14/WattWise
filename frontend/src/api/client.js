// Single integration point for the backend. Everything below is mocked
// for now; swap each function for a fetch() to the FastAPI service later.
import { history } from "../data/mock.js";

const BASE = import.meta.env.VITE_API_URL || "";

export async function fetchHistory() {
  // return fetch(`${BASE}/api/history`).then(r => r.json());
  return history;
}

export async function askCopilot(question, context) {
  // return fetch(`${BASE}/api/copilot`, {method:"POST", body: JSON.stringify({question, context})}).then(r=>r.json());
  await new Promise((r) => setTimeout(r, 600));
  const q = question.toLowerCase();
  const top = context.topAppliance;
  if (q.includes("high") || q.includes("why"))
    return `Your biggest consumer is the ${top.name} (~${top.kwh.toFixed(0)} kWh/month, ${top.share}% of usage). Cutting its use by 1 hour/day would noticeably lower your bill.`;
  if (q.includes("save") || q.includes("reduce"))
    return `Try the What-if page: raising AC temperature to 26°C and trimming 1 hour of runtime typically saves 10-15% on cooling energy.`;
  if (q.includes("slab"))
    return `You're projected at ~${context.units} units this month. Staying under 300 units keeps you out of the higher slab.`;
  return "This is a placeholder reply. Once the backend is connected, this assistant will answer using your own usage data and tariff rules.";
}

export async function extractBill(file) {
  // const form = new FormData(); form.append("file", file);
  // return fetch(`${BASE}/api/bill/extract`, {method:"POST", body: form}).then(r=>r.json());
  await new Promise((r) => setTimeout(r, 900));
  return { consumer: "Sample Consumer", period: "Nov 2025", units: 236, slab: "101-300", amount: 2064.4 };
}
