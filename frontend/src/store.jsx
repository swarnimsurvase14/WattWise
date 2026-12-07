import { createContext, useContext, useEffect, useState } from "react";
import { initialAppliances } from "./data/mock.js";

const Ctx = createContext(null);
export const useStore = () => useContext(Ctx);

export function StoreProvider({ children }) {
  const [appliances, setAppliances] = useState(() => {
    try {
      return JSON.parse(localStorage.getItem("ww_appliances")) || initialAppliances;
    } catch {
      return initialAppliances;
    }
  });
  useEffect(() => {
    try { localStorage.setItem("ww_appliances", JSON.stringify(appliances)); } catch {}
  }, [appliances]);

  const update = (id, patch) => setAppliances((l) => l.map((a) => (a.id === id ? { ...a, ...patch } : a)));
  const remove = (id) => setAppliances((l) => l.filter((a) => a.id !== id));
  const add = (a) => setAppliances((l) => [...l, { ...a, id: Date.now() }]);
  const reset = () => setAppliances(initialAppliances);

  return <Ctx.Provider value={{ appliances, update, remove, add, reset }}>{children}</Ctx.Provider>;
}
