import { useState } from "react";
import PageHead from "../components/PageHead.jsx";
import { extractBill } from "../api/client.js";

export default function BillUpload() {
  const [res, setRes] = useState(null);
  const [busy, setBusy] = useState(false);
  const onFile = async (e) => {
    const f = e.target.files?.[0];
    if (!f) return;
    setBusy(true);
    try {
      setRes(await extractBill(f));
    } catch {
      setRes({ error: "Couldn't reach the backend - is it running? (cd backend && uvicorn app.main:app --port 8000)" });
    }
    setBusy(false);
  };
  return (
    <>
      <PageHead title="Bill Upload" badge="UI preview" sub="Upload an electricity bill; a vision model will extract its fields. Output below is sample data." />
      <div className="card">
        <label className="drop" style={{ display: "block", cursor: "pointer" }}>
          {busy ? "Extracting…" : "Click to choose a bill image or PDF"}
          <input type="file" accept="image/*,.pdf" hidden onChange={onFile} />
        </label>
        {res && (
          <table style={{ marginTop: 16 }}>
            <tbody>
              {Object.entries(res).map(([k, v]) => (
                <tr key={k}><th style={{ width: 160 }}>{k}</th><td>{String(v)}</td></tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </>
  );
}
