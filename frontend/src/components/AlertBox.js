import React from "react";

export function VibrasiAlert({ value }){
  if(value >= 31) return <div className="alert-danger">Bahaya (≥31)</div>;
  if(value >= 16) return <div className="alert-warning">Peringatan (16–30)</div>;
  return <div className="alert-normal">Normal (≤15)</div>;
}

export function TempAlert({ value }){
  if(value >= 91) return <div className="alert-danger">Bahaya (≥91)</div>;
  if(value >= 76) return <div className="alert-warning">Peringatan (76–90)</div>;
  return <div className="alert-normal">Normal (≤75)</div>;
}
