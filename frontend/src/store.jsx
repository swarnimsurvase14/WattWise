import { createContext, useContext, useEffect, useState } from "react";
import { initialAppliances } from "./data/mock.js";
import {
  createAppliance,
  deleteAppliance,
  fetchAppliances,
  resetAppliances,
  updateAppliance,
} from "./api/client.js";

const Ctx = createContext(null);
export const useStore = () => useContext(Ctx);

function loadCached() {
  try {
    return JSON.parse(localStorage.getItem("ww_appliances")) || initialAppliances;
  } catch {
    return initialAppliances;
  }
}

export function StoreProvider({ children }) {
  const [appliances, setAppliances] = useState(loadCached);
  // Whether the backend answered on startup. Appliance edits still apply
  // instantly to local state either way (so the UI never stalls on a
  // network round trip) - this only governs whether we also try to
  // persist each change to the backend, and lets a page show a note if
  // it wants to (not currently surfaced in the UI).
  const [backendOnline, setBackendOnline] = useState(false);

  useEffect(() => {
    fetchAppliances()
      .then((list) => {
        setAppliances(list);
        setBackendOnline(true);
      })
      .catch(() => {
        // Backend not running (or unreachable) - stay on whatever was
        // cached locally / the sample data, same as before the backend
        // existed. Nothing else needs to change for this to work.
        setBackendOnline(false);
      });
  }, []);

  useEffect(() => {
    try {
      localStorage.setItem("ww_appliances", JSON.stringify(appliances));
    } catch {
      /* private browsing / storage disabled - fine, it's just a cache */
    }
  }, [appliances]);

  const update = (id, patch) => {
    setAppliances((l) => l.map((a) => (a.id === id ? { ...a, ...patch } : a)));
    if (backendOnline) updateAppliance(id, patch).catch(() => {});
  };

  const remove = (id) => {
    setAppliances((l) => l.filter((a) => a.id !== id));
    if (backendOnline) deleteAppliance(id).catch(() => {});
  };

  const add = (a) => {
    if (backendOnline) {
      createAppliance(a)
        .then((created) => setAppliances((l) => [...l, created]))
        .catch(() => setAppliances((l) => [...l, { ...a, id: Date.now() }]));
    } else {
      setAppliances((l) => [...l, { ...a, id: Date.now() }]);
    }
  };

  const reset = () => {
    if (backendOnline) {
      resetAppliances()
        .then(setAppliances)
        .catch(() => setAppliances(initialAppliances));
    } else {
      setAppliances(initialAppliances);
    }
  };

  return (
    <Ctx.Provider value={{ appliances, update, remove, add, reset, backendOnline }}>
      {children}
    </Ctx.Provider>
  );
}
