export const monthlyKwh = (a) => ((a.watts / 1000) * a.hours * 30);

export function byRoom(appliances) {
  const map = {};
  appliances.forEach((a) => (map[a.room] = (map[a.room] || 0) + monthlyKwh(a)));
  return Object.entries(map).map(([room, kwh]) => ({ room, kwh: +kwh.toFixed(1) }));
}

export function totalKwh(appliances) {
  return appliances.reduce((s, a) => s + monthlyKwh(a), 0);
}

// Naive placeholder forecast: average of same-season trend. Replaced by ML service.
export function forecast(history, n = 3) {
  const last = history.slice(-3).map((h) => h.units);
  const avg = last.reduce((a, b) => a + b, 0) / last.length;
  const slope = (last[2] - last[0]) / 2;
  return Array.from({ length: n }, (_, i) => {
    const v = Math.max(0, avg + slope * (i + 1) * 0.6);
    return { units: Math.round(v), low: Math.round(v * 0.9), high: Math.round(v * 1.1) };
  });
}
