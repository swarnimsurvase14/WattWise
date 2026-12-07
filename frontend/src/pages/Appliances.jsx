import { useState } from "react";
import PageHead from "../components/PageHead.jsx";
import { useStore } from "../store.jsx";
import { monthlyKwh } from "../lib/energy.js";

const ROOMS = ["Bedroom", "Kitchen", "Living Room", "Bathroom", "Other"];

export default function Appliances() {
  const { appliances, update, remove, add, reset } = useStore();
  const [draft, setDraft] = useState({ room: "Bedroom", name: "", watts: 100, hours: 1 });
  const submit = (e) => {
    e.preventDefault();
    if (!draft.name.trim()) return;
    add({ ...draft, watts: +draft.watts, hours: +draft.hours });
    setDraft({ ...draft, name: "" });
  };
  return (
    <>
      <PageHead title="Rooms & Appliances" sub="Edit power ratings and daily hours. Everything recalculates live." />
      <div className="card">
        <table>
          <thead><tr><th>Room</th><th>Appliance</th><th>Watts</th><th>Hours/day</th><th>kWh/month</th><th /></tr></thead>
          <tbody>
            {appliances.map((a) => (
              <tr key={a.id}>
                <td>{a.room}</td>
                <td>{a.name}</td>
                <td><input type="number" min="0" value={a.watts} onChange={(e) => update(a.id, { watts: +e.target.value })} /></td>
                <td><input type="number" min="0" max="24" step="0.1" value={a.hours} onChange={(e) => update(a.id, { hours: +e.target.value })} /></td>
                <td>{monthlyKwh(a).toFixed(1)}</td>
                <td><button className="btn ghost sm" onClick={() => remove(a.id)}>Remove</button></td>
              </tr>
            ))}
          </tbody>
        </table>
        <form className="row" style={{ marginTop: 16, flexWrap: "wrap" }} onSubmit={submit}>
          <select value={draft.room} onChange={(e) => setDraft({ ...draft, room: e.target.value })}>
            {ROOMS.map((r) => <option key={r}>{r}</option>)}
          </select>
          <input placeholder="Appliance name" value={draft.name} onChange={(e) => setDraft({ ...draft, name: e.target.value })} />
          <input type="number" min="0" value={draft.watts} onChange={(e) => setDraft({ ...draft, watts: e.target.value })} />
          <input type="number" min="0" max="24" step="0.1" value={draft.hours} onChange={(e) => setDraft({ ...draft, hours: e.target.value })} />
          <button className="btn" type="submit">Add</button>
          <button className="btn ghost" type="button" onClick={reset}>Reset sample data</button>
        </form>
      </div>
    </>
  );
}
