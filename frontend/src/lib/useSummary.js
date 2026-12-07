import { useMemo } from "react";
import { useStore } from "../store.jsx";
import { monthlyKwh, totalKwh, byRoom } from "./energy.js";
import { computeBill, CO2_KG_PER_KWH } from "./tariff.js";

export function useSummary() {
  const { appliances } = useStore();
  return useMemo(() => {
    const units = totalKwh(appliances);
    const bill = computeBill(units);
    const ranked = appliances
      .map((a) => ({ ...a, kwh: monthlyKwh(a) }))
      .sort((a, b) => b.kwh - a.kwh)
      .map((a) => ({ ...a, share: Math.round((a.kwh / (units || 1)) * 100) }));
    return { appliances, units, bill, ranked, top: ranked[0], rooms: byRoom(appliances), co2: units * CO2_KG_PER_KWH };
  }, [appliances]);
}
