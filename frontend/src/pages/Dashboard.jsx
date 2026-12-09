import { Bar, BarChart, CartesianGrid, Cell, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import PageHead from "../components/PageHead.jsx";
import Stat from "../components/Stat.jsx";
import { useSummary } from "../lib/useSummary.js";

const COLORS = ["#0f766e", "#2563eb", "#d97706", "#7c3aed", "#db2777", "#64748b"];

export default function Dashboard() {
  const s = useSummary();
  const top5 = s.ranked.slice(0, 5).map((a) => ({ name: a.name.split(" (")[0], value: +a.kwh.toFixed(1) }));
  return (
    <>
      <PageHead title="Dashboard" sub="Estimated monthly usage based on your appliances." />
      <div className="grid g4">
        <Stat label="Monthly usage" value={`${s.units.toFixed(0)} kWh`} hint="from appliance inputs" />
        <Stat label="Estimated bill" value={`₹${s.bill.total.toFixed(0)}`} hint="slab tariff + fixed + duty" />
        <Stat label="Top consumer" value={s.top.name.split(" (")[0]} hint={`${s.top.share}% of usage`} />
        <Stat label="CO₂ footprint" value={`${s.co2.toFixed(0)} kg`} hint="per month (grid avg.)" />
      </div>
      <div className="grid g2" style={{ marginTop: 16 }}>
        <div className="card">
          <h3>Usage by room (kWh / month)</h3>
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={s.rooms}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--line)" />
              <XAxis dataKey="room" tick={{ fill: "var(--muted)", fontSize: 12 }} />
              <YAxis tick={{ fill: "var(--muted)", fontSize: 12 }} />
              <Tooltip />
              <Bar dataKey="kwh" fill="var(--c1)" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
        <div className="card">
          <h3>Top 5 appliances</h3>
          <ResponsiveContainer width="100%" height={260}>
            <PieChart>
              <Pie data={top5} dataKey="value" nameKey="name" innerRadius={55} outerRadius={95} paddingAngle={2}>
                {top5.map((_, i) => <Cell key={i} fill={COLORS[i]} />)}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
          <div className="chips">
            {top5.map((d, i) => (
              <span key={`${d.name}-${i}`} style={{ fontSize: 12, color: "var(--muted)" }}>
                <b style={{ color: COLORS[i] }}>●</b> {d.name}
              </span>
            ))}
          </div>
        </div>
      </div>
      <div className="card" style={{ marginTop: 16 }}>
        <h3>Bill breakdown</h3>
        <table>
          <thead><tr><th>Slab (units)</th><th>Units</th><th>Rate (₹)</th><th>Cost (₹)</th></tr></thead>
          <tbody>
            {s.bill.breakdown.map((b) => (
              <tr key={b.range}><td>{b.range}</td><td>{b.units.toFixed(0)}</td><td>{b.rate.toFixed(2)}</td><td>{b.cost.toFixed(0)}</td></tr>
            ))}
            <tr><td colSpan={3}>Fixed charge</td><td>{s.bill.fixedCharge}</td></tr>
            <tr><td colSpan={3}>Electricity duty</td><td>{s.bill.duty.toFixed(0)}</td></tr>
            <tr><td colSpan={3}><b>Total</b></td><td><b>{s.bill.total.toFixed(0)}</b></td></tr>
          </tbody>
        </table>
        <p className="sub" style={{ margin: "10px 0 0", fontSize: 12 }}>Tariff values are illustrative placeholders.</p>
      </div>
    </>
  );
}
