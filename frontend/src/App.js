import React from "react";
import { BrowserRouter as Router, Routes, Route, Link, Navigate } from "react-router-dom";
import DashboardPage from "./pages/DashboardPage";
import VibrasiPage from "./pages/VibrasiPage";
import TempPage from "./pages/TempPage";

export default function App(){
  return (
    <Router>
      <div className="app" style={{ display: "flex", flexDirection: "column", alignItems: "center", minHeight: "100vh" }}>
        <header>
          <h1 style={{ marginBottom: 20, textAlign: "center" }}>Machine Prediction System</h1>
        </header>

        <main style={{ width: "100%", maxWidth: "800px" }}>
          <Routes>
            <Route path="/" element={<DashboardPage />} />
            <Route path="/dashboard" element={<DashboardPage />} />
            <Route path="/vibrasi" element={<VibrasiPage />} />
            <Route path="/temperatur" element={<TempPage />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}
