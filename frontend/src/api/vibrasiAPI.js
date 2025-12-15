import axios from "axios";
const BASE = "http://127.0.0.1:8000";

export async function forecastVibrasi(file){
  const form = new FormData();
  form.append("file", file);
  const res = await axios.post(`${BASE}/forecast_vibrasi_30`, form, {
    headers: {"Content-Type": "multipart/form-data"}
  });
  return res.data;
}
