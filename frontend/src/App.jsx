import { useState } from "react";
import Dashboard from "./pages/Dashboard";
import CostPredictor from "./pages/CostPredictor";
import ObjectDetector from "./pages/ObjectDetector";
import TimeEstimator from "./pages/TimeEstimator";
import WorkloadManager from "./pages/WorkloadManager";
import "./App.css";

const NAV_ITEMS = [
  { id: "dashboard", label: "Dashboard", icon: "⬡" },
  { id: "cost", label: "Cost Prediction", icon: "◈" },
  { id: "detection", label: "Object Detection", icon: "◉" },
  { id: "time", label: "Time Estimation", icon: "◷" },
  { id: "workload", label: "Workload Balancer", icon: "⬡" },
];

export default function App() {
  const [activePage, setActivePage] = useState("dashboard");

  const renderPage = () => {
    switch (activePage) {
      case "cost": return <CostPredictor />;
      case "detection": return <ObjectDetector />;
      case "time": return <TimeEstimator />;
      case "workload": return <WorkloadManager />;
      default: return <Dashboard setPage={setActivePage} />;
    }
  };

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <span className="brand-icon">✦</span>
          <div>
            <div className="brand-name">AutoCleanPro</div>
            <div className="brand-sub">AI Management System</div>
          </div>
        </div>
        <nav>
          {NAV_ITEMS.map(item => (
            <button
              key={item.id}
              className={`nav-item ${activePage === item.id ? "active" : ""}`}
              onClick={() => setActivePage(item.id)}
            >
              <span className="nav-icon">{item.icon}</span>
              <span>{item.label}</span>
            </button>
          ))}
        </nav>
        <div className="sidebar-footer">
          <div className="status-dot"></div>
          <span>System Online</span>
        </div>
      </aside>
      <main className="main-content">
        {renderPage()}
      </main>
    </div>
  );
}
