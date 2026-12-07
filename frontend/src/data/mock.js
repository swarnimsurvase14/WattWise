// Mock data. Replaced by real API responses once the backend exists.
export const initialAppliances = [
  { id: 1, room: "Bedroom", name: "Air Conditioner (1.5 ton)", watts: 1500, hours: 3 },
  { id: 2, room: "Bedroom", name: "Ceiling Fan", watts: 75, hours: 10 },
  { id: 3, room: "Bedroom", name: "LED Bulb", watts: 9, hours: 6 },
  { id: 4, room: "Kitchen", name: "Refrigerator (compressor duty)", watts: 150, hours: 8 },
  { id: 5, room: "Kitchen", name: "Microwave", watts: 1200, hours: 0.5 },
  { id: 6, room: "Kitchen", name: "Mixer Grinder", watts: 500, hours: 0.3 },
  { id: 7, room: "Living Room", name: "Television (LED)", watts: 100, hours: 5 },
  { id: 8, room: "Living Room", name: "Ceiling Fan", watts: 75, hours: 10 },
  { id: 9, room: "Living Room", name: "Wi-Fi Router", watts: 12, hours: 24 },
  { id: 10, room: "Bathroom", name: "Water Heater (Geyser)", watts: 2000, hours: 0.5 },
  { id: 11, room: "Bathroom", name: "Exhaust Fan", watts: 30, hours: 1 },
];

// Past 12 months of billed units (sample).
export const history = [
  { month: "Jan", units: 205 },
  { month: "Feb", units: 198 },
  { month: "Mar", units: 242 },
  { month: "Apr", units: 331 },
  { month: "May", units: 402 },
  { month: "Jun", units: 371 },
  { month: "Jul", units: 318 },
  { month: "Aug", units: 305 },
  { month: "Sep", units: 322 },
  { month: "Oct", units: 281 },
  { month: "Nov", units: 236 },
  { month: "Dec", units: 214 },
];
