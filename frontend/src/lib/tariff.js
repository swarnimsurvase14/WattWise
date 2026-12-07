// Illustrative slab tariff. NOT an official rate card; replace with real
// state/utility tariffs (e.g. MSEDCL) in the backend tariff engine.
export const TARIFF = {
  slabs: [
    { upTo: 100, rate: 5.0 },
    { upTo: 300, rate: 10.0 },
    { upTo: 500, rate: 14.0 },
    { upTo: Infinity, rate: 16.0 },
  ],
  fixedCharge: 120,
  dutyPercent: 16,
};

export function computeBill(units, tariff = TARIFF) {
  let remaining = units;
  let prev = 0;
  let energyCharge = 0;
  const breakdown = [];
  for (const s of tariff.slabs) {
    const inSlab = Math.max(0, Math.min(remaining, s.upTo - prev));
    if (inSlab > 0) {
      const cost = inSlab * s.rate;
      energyCharge += cost;
      breakdown.push({ range: `${prev + 1}-${s.upTo === Infinity ? "+" : s.upTo}`, units: inSlab, rate: s.rate, cost });
    }
    remaining -= inSlab;
    prev = s.upTo;
    if (remaining <= 0) break;
  }
  const subtotal = energyCharge + tariff.fixedCharge;
  const duty = (subtotal * tariff.dutyPercent) / 100;
  return { energyCharge, fixedCharge: tariff.fixedCharge, duty, total: subtotal + duty, breakdown };
}

export const CO2_KG_PER_KWH = 0.82; // approx. India grid average
