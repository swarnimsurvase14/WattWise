import { useState } from "react";
import PageHead from "../components/PageHead.jsx";
import Stat from "../components/Stat.jsx";
import { useSummary } from "../lib/useSummary.js";
import { computeBill, CO2_KG_PER_KWH } from "../lib/tariff.js";

export default function WhatIf() {
  const s = useSummary();
  const [acCut, setAcCut] = useState(1);
  const [acTemp, setAcTemp] = useState(24);
  const [led, setLed] = useState(false);

  const ac = s.ranked.find((a) => /air cond/i.test(a.name));
  let saved = 0;
  if (ac) {
    const hours = Math.max(0, ac.hours - acCut);
    const tempFactor = 1 - Math.max(0, acTemp - 24) * 0.06; // ~6% per °C above 24
    saved += ac.kwh - ((ac.watts / 1000) * hours * 30 * tempFactor);
  }
  if (led) {
    s.ranked.filter((a) => /television/i.test(a.name)).forEach((a) => (saved += a.kwh * 0.15));
  }
  saved = Math.max(0, saved);
  const newUnits = s.units - saved;
  const newBill = computeBill(newUnits).total;

  return (
    <>
      <PageHead title="What-if Simulator" sub="See how changes in habits affect your bill. Rule-based now; model-driven later." />
      <div className="grid g2">
        <div className="card">
          <h3>Adjust</h3>
          <label>Reduce AC runtime by <b>{acCut} h/day</b></label>
          <input type="range" min="0" max="6" step="0.5" value={acCut} onChange={(e) => setAcCut(+e.target.value)} />
          <br /><br />
          <label>AC temperature: <b>{acTemp}°C</b></label>
          <input type="range" min="22" max="28" value={acTemp} onChange={(e) => setAcTemp(+e.target.value)} />
          <br /><br />
          <label className="row"><input type="checkbox" checked={led} onChange={(e) => setLed(e.target.checked)} /> Switch to an energy-efficient TV</label>
        </div>
        <div className="grid" style={{ gridTemplateColumns: "1fr 1fr" }}>
          <Stat label="Units saved / month" value={`${saved.toFixed(0)} kWh`} />
          <Stat label="Money saved / month" value={<span className="pos">₹{(s.bill.total - newBill).toFixed(0)}</span>} />
          <Stat label="New estimated bill" value={`₹${newBill.toFixed(0)}`} hint={`was ₹${s.bill.total.toFixed(0)}`} />
          <Stat label="CO₂ avoided" value={`${(saved * CO2_KG_PER_KWH).toFixed(0)} kg`} />
        </div>
      </div>
    </>
  );
}
