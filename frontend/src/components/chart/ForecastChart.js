import React from "react";
import { LineChart, Line, XAxis, YAxis, Tooltip, Legend, ResponsiveContainer } from "recharts";

export default function ForecastChart({ data }) {
  return (
    <ResponsiveContainer width="100%" height={360}>
      <LineChart data={data}>
        <XAxis dataKey="timestamp" tick={{ fontSize: 11 }} />
        <YAxis />
        <Tooltip />
        <Legend />

        {/* History (Actual) */}
        <Line type="monotone" dataKey="actual" stroke="#4a90e2" name="History" dot={false} />

        {/* Prediksi model pada data history */}
        <Line type="monotone" dataKey="predicted" stroke="#f39c12" name="Prediksi Historis" dot={false} />

        {/* Forecast Future */}
        <Line
          type="monotone"
          dataKey="forecast"
          stroke="#e74c3c"
          name="Forecast 30 Hari"
          strokeDasharray="4 4"
          dot={false}
        />
      </LineChart>
    </ResponsiveContainer>
  );
}
