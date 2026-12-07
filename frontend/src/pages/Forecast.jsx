import { useEffect, useState } from "react";
import { CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import PageHead from "../components/PageHead.jsx";
import { fetchHistory } from "../api/client.js";
import { forecast } from "../lib/energy.js";
import { computeBill } from "../lib/tariff.js";

const NEXT = ["Jan", "Feb", "Mar"];

export default function Forecast() {
  const [hist, setHist] = useState([]);
  useEffect(() => { fetchHistory().then(setHist); }, []);
  if (!hist.length) return null;
  const f = forecast(hist, 3);
  const data = [
    ...hist.map((h) => ({ month: h.month, actual: h.units })),
    ...f.map((p, i) => ({ month: NEXT[i] + "*", predicted: p.units, low: p.low, high: p.high })),
  ];
  data[hist.length - 1].predicted = hist[hist.length - 1].units;
  return (
    <>
      <PageHead title="Bill Forecast" badge="placeholder model" sub="Next 3 months. A naive trend estimate for now, to be replaced by the ML service (Prophet / XGBoost)." />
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
        {f.map((p, i) => (
          <div className="card stat" key={i}>
            <div className="label">{NEXT[i]} (forecast)</div>
            <div className="value">{p.units} kWh</div>
            <div className="hint">≈ ₹{computeBill(p.units).total.toFixed(0)}</div>
          </div>
        ))}
      </div>
    </>
  );
}
