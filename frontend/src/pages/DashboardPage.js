import React from "react";
import { Link } from "react-router-dom";

export default function DashboardPage(){
  return (
    <div className="page-container">
      <h1 style={{ marginBottom: 10 }}>Dashboard</h1>
      <p style={{ color:"#555" }}>Sistem Prediksi Getaran & Temperatur Mesin</p>

      <div className="dashboard-grid">

        <div className="card-dashboard">
          <h3>Prediksi Vibrasi</h3>
          <p>Prediksi kondisi getaran + forecasting 30 hari.</p>
          <Link to="/vibrasi">
            <button className="btn-primary">Buka Halaman Vibrasi</button>
          </Link>
        </div>

        <div className="card-dashboard">
          <h3>Prediksi Temperatur</h3>
          <p>Prediksi suhu mesin + forecasting 30 hari.</p>
          <Link to="/temperatur">
            <button className="btn-primary btn-danger">Buka Halaman Temperatur</button>
          </Link>
        </div>

      </div>
    </div>
  );
}
