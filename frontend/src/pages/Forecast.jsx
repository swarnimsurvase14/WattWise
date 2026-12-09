import { useEffect, useState } from "react";
import { CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import PageHead from "../components/PageHead.jsx";
import { fetchForecast, fetchHistory } from "../api/client.js";
import { forecast as localForecast } from "../lib/energy.js";
import { computeBill } from "../lib/tariff.js";

const NEXT = ["Jan", "Feb", "Mar"];
const HORIZON = 3;

export default function Forecast() {
  const [hist, setHist] = useState([]);
  const [fc, setFc] = useState(null); // { forecast: [{month, units, low, high}], model_used, notes }

  useEffect(() => {
    fetchHistory().then((h) => {
      setHist(h);
      fetchForecast(HORIZON)
        .then(setFc)
        .catch(() => {
          // Backend or ml/ service not running - fall back to the old
          // in-browser naive estimate rather than showing nothing.
          const naive = localForecast(h, HORIZON);
          setFc({
            forecast: naive.map((p, i) => ({ month: NEXT[i], ...p })),
            model_used: "local-fallback (naive)",
            notes: "Backend/ML service unreachable - showing an in-browser placeholder estimate instead.",
          });
        });
    });
  }, []);

  if (!hist.length || !fc) return null;

  const data = [
    ...hist.map((h) => ({ month: h.month, actual: h.units })),
    ...fc.forecast.map((p) => ({ month: `${p.month}*`, predicted: p.units, low: p.low, high: p.high })),
  ];
  data[hist.length - 1].predicted = hist[hist.length - 1].units;

  return (
    <>
      <PageHead
        title="Bill Forecast"
        badge={fc.model_used}
        sub={fc.notes || `Next ${HORIZON} months, from the ML service.`}
      />
      <div className="card">
        <ResponsiveContainer width="100%" height={320}>
          <LineChart data={data}>
            <CartesianGrid strokeDasharray="3 3" stroke="var(--line)" />
            <XAxis dataKey="month" tick={{ fill: "var(--muted)", fontSize: 12 }} />
            <YAxis tick={{ fill: "var(--muted)", fontSize: 12 }} />
            <Tooltip />
            <Legend />
            <Line type="monotone" dataKey="actual" stroke="var(--c1)" strokeWidth={2.5} dot={false} name="Actual units" />
            <Line type="monotone" dataKey="predicted" stroke="var(--c3)" strokeWidth={2.5} strokeDasharray="6 4" dot name="Predicted units" />
            <Line type="monotone" dataKey="low" stroke="var(--muted)" strokeDasharray="2 4" dot={false} name="Low" />
            <Line type="monotone" dataKey="high" stroke="var(--muted)" strokeDasharray="2 4" dot={false} name="High" />
          </LineChart>
        </ResponsiveContainer>
      </div>
      <div className="grid g4" style={{ marginTop: 16 }}>
        {fc.forecast.map((p, i) => (
          <div className="card stat" key={i}>
            <div className="label">{p.month} (forecast)</div>
            <div className="value">{p.units} kWh</div>
            <div className="hint">≈ ₹{computeBill(p.units).total.toFixed(0)}</div>
          </div>
        ))}
      </div>
    </>
  );
}
