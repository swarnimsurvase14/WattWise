import { useRef, useState, useEffect } from "react";
import PageHead from "../components/PageHead.jsx";
import { askCopilot } from "../api/client.js";

const SUGGESTIONS = ["Why is my bill high?", "How can I save electricity?", "Which slab will I fall in?"];

export default function Copilot() {
  const [msgs, setMsgs] = useState([{ role: "bot", text: "Hi! Ask me about your usage, bill or ways to save." }]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const end = useRef(null);
  useEffect(() => { end.current?.scrollIntoView({ behavior: "smooth" }); }, [msgs]);

  const send = async (text) => {
    if (!text.trim() || busy) return;
    setMsgs((m) => [...m, { role: "user", text }]);
    setInput(""); setBusy(true);
    try {
      const reply = await askCopilot(text);
      setMsgs((m) => [...m, { role: "bot", text: reply }]);
    } catch {
      setMsgs((m) => [...m, { role: "bot", text: "Couldn't reach the backend - is it running? (cd backend && uvicorn app.main:app --port 8000)" }]);
    }
    setBusy(false);
  };

  return (
    <>
      <PageHead title="AI Copilot" badge="UI preview" sub="Chat interface. Replies are canned until the LLM + RAG backend is connected." />
      <div className="card">
        <div className="chat">
          {msgs.map((m, i) => <div key={i} className={`msg ${m.role}`}>{m.text}</div>)}
          {busy && <div className="msg bot">Thinking…</div>}
          <div ref={end} />
        </div>
        <div className="chips">
          {SUGGESTIONS.map((q) => <span key={q} className="chip" onClick={() => send(q)}>{q}</span>)}
        </div>
        <form className="row" onSubmit={(e) => { e.preventDefault(); send(input); }}>
          <input style={{ flex: 1 }} value={input} onChange={(e) => setInput(e.target.value)} placeholder="Ask about your energy usage…" />
          <button className="btn" type="submit" disabled={busy}>Send</button>
        </form>
      </div>
    </>
  );
}
