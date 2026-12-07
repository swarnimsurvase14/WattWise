import { NavLink, Route, Routes } from "react-router-dom";
import Dashboard from "./pages/Dashboard.jsx";
import Appliances from "./pages/Appliances.jsx";
import Forecast from "./pages/Forecast.jsx";
import WhatIf from "./pages/WhatIf.jsx";
import Copilot from "./pages/Copilot.jsx";
import BillUpload from "./pages/BillUpload.jsx";

const links = [
  ["/", "Dashboard"],
  ["/appliances", "Rooms & Appliances"],
  ["/forecast", "Forecast"],
  ["/what-if", "What-if Simulator"],
  ["/copilot", "AI Copilot"],
  ["/bill", "Bill Upload"],
];

export default function App() {
  return (
    <div className="app">
      <aside className="side">
        <div className="logo">Watt<span>Wise</span></div>
        <nav className="nav">
          {links.map(([to, label]) => (
            <NavLink key={to} to={to} end={to === "/"} className={({ isActive }) => (isActive ? "active" : "")}>
              {label}
            </NavLink>
          ))}
        </nav>
      </aside>
      <main className="main">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/appliances" element={<Appliances />} />
          <Route path="/forecast" element={<Forecast />} />
          <Route path="/what-if" element={<WhatIf />} />
          <Route path="/copilot" element={<Copilot />} />
          <Route path="/bill" element={<BillUpload />} />
        </Routes>
      </main>
    </div>
  );
}
