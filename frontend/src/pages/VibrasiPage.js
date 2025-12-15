import React, { useState } from "react";
import FileUpload from "../components/FileUpload";
import ForecastChart from "../components/chart/ForecastChart";
import { VibrasiAlert } from "../components/AlertBox";
import { forecastVibrasi } from "../api/vibrasiAPI";

export default function VibrasiPage() {
  const [data, setData] = useState(null);

  // Fungsi untuk mendapatkan nilai terakhir (prediksi atau forecast)
  const getLatestValue = () => {
    if (!data) return null;
    
    // Cari nilai terakhir dari data
    for (let i = data.length - 1; i >= 0; i--) {
      const item = data[i];
      if (item.forecast !== undefined) return item.forecast;
      if (item.predicted !== undefined) return item.predicted;
      if (item.actual !== undefined) return item.actual;
    }
    return null;
  };

  const handleUpload = async (file) => {
    const res = await forecastVibrasi(file);

    const history = res.history;
    const future = res.forecast_30_days;

    const merged = [
      ...history.map(h => ({
        timestamp: h.timestamp,
        actual: h.actual,
        predicted: h.predicted
      })),
      ...future.map(f => ({
        timestamp: f.timestamp,
        forecast: f.predicted
      })),
    ];

    setData(merged);
  };

  return (
    <div className="container">
      <h2>Prediksi + Forecast Vibrasi 30 Hari</h2>

      <FileUpload onUpload={handleUpload} />

      {data && (
        <div style={{ marginTop: 20 }}>
          <ForecastChart data={data} />
          
          {/* Alert Box untuk status vibrasi */}
          <div style={{ marginTop: 20, padding: 16, backgroundColor: '#f9f9f9', borderRadius: 8 }}>
            <h4>Status Vibrasi Terkini:</h4>
            <div style={{ fontSize: 18, marginTop: 8 }}>
              {getLatestValue() !== null ? (
                <>
                  <span>Nilai: {getLatestValue().toFixed(2)}</span>
                  <VibrasiAlert value={getLatestValue()} />
                </>
              ) : (
                <span>Data tidak tersedia</span>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
