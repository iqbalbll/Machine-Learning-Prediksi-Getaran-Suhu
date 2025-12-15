# backend/main.py
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import joblib, traceback, pandas as pd
from datetime import datetime, timedelta
from utils_vibrasi import preprocess_vibrasi
from utils_temp import preprocess_temp
import numpy as np

def generate_features_for_forecast(history_df, last_pred=None):
    """Generate features for the next forecast step based on historical data."""
    df = history_df.copy()
    
    # Add the last prediction as the most recent value if provided
    if last_pred is not None:
        last_date = df['TIMESTAMP'].max()
        new_row = pd.DataFrame([{
            'TIMESTAMP': last_date + timedelta(days=1),
            'VALUE': last_pred
        }])
        df = pd.concat([df, new_row], ignore_index=True)
    
    # Sort by timestamp
    df = df.sort_values('TIMESTAMP').reset_index(drop=True)
    
    # Calculate MA7
    df['MA7'] = df['VALUE'].rolling(window=7).mean()
    
    # Calculate lag features
    df['lag1'] = df['VALUE'].shift(1)
    df['lag2'] = df['VALUE'].shift(2)
    df['lag7'] = df['VALUE'].shift(7)
    df['lag14'] = df['VALUE'].shift(14)
    
    # Time features
    df['dayofweek'] = df['TIMESTAMP'].dt.dayofweek
    df['month'] = df['TIMESTAMP'].dt.month
    
    # Rolling features
    df['rolling_mean_3'] = df['VALUE'].rolling(window=3).mean()
    df['rolling_std_7'] = df['VALUE'].rolling(window=7).std()
    
    # Return the last row (most recent) features
    features = df[['MA7', 'lag1', 'lag2', 'lag7', 'lag14', 'dayofweek', 'month', 'rolling_mean_3', 'rolling_std_7']].iloc[-1:]
    
    return features

def generate_features_for_forecast_temp(history_df, last_pred=None):
    """
    Generate next-day features for TEMP forecasting 
    using SAME feature engineering as training utils.
    """
    df = history_df.copy()

    # Tambahkan prediksi hari sebelumnya
    if last_pred is not None:
        last_date = df["TIMESTAMP"].max()
        df = pd.concat([
            df,
            pd.DataFrame([{
                "TIMESTAMP": last_date + timedelta(days=1),
                "VALUE": last_pred
            }])
        ], ignore_index=True)

    df = df.sort_values("TIMESTAMP").reset_index(drop=True)

    # ------- FEATURE ENGINEERING (SAMA PERSIS UTILS_TEMP) -------
    df["day"] = df["TIMESTAMP"].dt.day
    df["dayofweek"] = df["TIMESTAMP"].dt.dayofweek
    df["month"] = df["TIMESTAMP"].dt.month
    df["year"] = df["TIMESTAMP"].dt.year

    for lag in [1, 2, 3, 7, 14]:
        df[f"lag_{lag}"] = df["VALUE"].shift(lag)

    df["rolling_mean_3"] = df["VALUE"].rolling(3).mean()
    df["rolling_mean_7"] = df["VALUE"].rolling(7).mean()
    df["rolling_std_7"] = df["VALUE"].rolling(7).std()

    df["diff_1"] = df["VALUE"].diff(1)
    df["diff_7"] = df["VALUE"].diff(7)

    df = df.dropna().reset_index(drop=True)

    # Ambil satu baris terakhir fitur
    df_last = df.iloc[-1:][feat_t]

    return df_last



app = FastAPI(title="Machine Prediction API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000","http://127.0.0.1:3000","*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# load models
try:
    saved_v = joblib.load("model_vibrasi.pkl")
    if isinstance(saved_v, dict) and "model" in saved_v and "feature_names" in saved_v:
        model_v = saved_v["model"]
        feat_v = saved_v["feature_names"]
    else:
        model_v = saved_v
        feat_v = ["MA7","lag1","lag2","lag7","lag14","dayofweek","month","rolling_mean_3","rolling_std_7"]
except Exception as e:
    raise RuntimeError(f"Cannot load model_vibrasi.pkl: {e}")

try:
    saved_t = joblib.load("model_temp.pkl")
    if isinstance(saved_t, dict) and "model" in saved_t and "feature_names" in saved_t:
        model_t = saved_t["model"]
        feat_t = saved_t["feature_names"]
    else:
        model_t = saved_t
        feat_t = ["dayofweek", "month", "year", "lag_1", "lag_2", "lag_3", "lag_7", "lag_14", "rolling_mean_7", "rolling_std_7", "rolling_mean_3", "diff_1", "diff_7"]
    model_temp_available = True
except Exception as e:
    print(f"Warning: Cannot load model_temp.pkl: {e}")
    model_t = None
    feat_t = None
    model_temp_available = False

@app.post("/predict_vibrasi")
async def predict_vibrasi(file: UploadFile = File(...)):
    try:
        contents = await file.read()
        df_raw = pd.read_csv(pd.io.common.BytesIO(contents))
        X, timestamps, history = preprocess_vibrasi(df_raw)

        # check features match
        missing = [c for c in feat_v if c not in X.columns]
        if missing:
            raise HTTPException(status_code=400, detail={"error":"Missing features", "missing": missing})

        X = X[feat_v]
        if X.isnull().any().any():
            raise HTTPException(status_code=400, detail="NA in features after preprocessing")

        preds = model_v.predict(X)

        # build response rows: combine timestamps + actual (if exist in history aligned) + predicted
        rows = []
        for i,p in enumerate(preds):
            ts = pd.to_datetime(timestamps.iloc[i]).date().isoformat()
            # find actual from history where TIMESTAMP equals this date
            actual_row = history[history['TIMESTAMP'].dt.date == pd.to_datetime(timestamps.iloc[i]).date()]
            actual = float(actual_row['VALUE'].iloc[0]) if not actual_row.empty else None
            rows.append({"timestamp": ts, "actual": actual, "predicted": float(round(p,2))})

        return {"rows": rows, "count": len(rows)}
    except HTTPException as he:
        raise he
    except Exception as e:
        tb = traceback.format_exc()
        raise HTTPException(status_code=500, detail={"error":str(e), "trace": tb})

@app.post("/predict_temp")
async def predict_temp(file: UploadFile = File(...)):
    if not model_temp_available:
        raise HTTPException(status_code=503, detail="Temperature model not available")
    try:
        contents = await file.read()
        df_raw = pd.read_csv(pd.io.common.BytesIO(contents))

        # PAKAI UTILS TEMP BARU
        X, timestamps, history = preprocess_temp(df_raw)

        missing = [c for c in feat_t if c not in X.columns]
        if missing:
            raise HTTPException(status_code=400, detail={"error":"Missing features", "missing": missing})

        X = X[feat_t]

        if X.isnull().any().any():
            raise HTTPException(status_code=400, detail="NA in features after preprocessing" )

        preds = model_t.predict(X)

        rows = []
        for i, p in enumerate(preds):
            ts = timestamps.iloc[i].date().isoformat()
            actual_row = history[history["TIMESTAMP"].dt.date == timestamps.iloc[i].date()]
            actual = float(actual_row["VALUE"].iloc[0]) if not actual_row.empty else None

            rows.append({
                "timestamp": ts,
                "actual": actual,
                "predicted": float(round(p, 2))
            })

        return {"rows": rows, "count": len(rows)}

    except Exception as e:
        raise HTTPException(status_code=500, detail={"error": str(e), "trace": traceback.format_exc()})


@app.post("/forecast_vibrasi_30")
async def forecast_vibrasi_30(file: UploadFile = File(...)):
    try:
        contents = await file.read()
        df_raw = pd.read_csv(pd.io.common.BytesIO(contents))

        # PREPROCESS
        X_hist, timestamps_hist, history_df = preprocess_vibrasi(df_raw)

        history_output = []
        for i in range(len(X_hist)):
            ts = timestamps_hist.iloc[i].date().isoformat()
            pred_hist = float(round(model_v.predict(X_hist.iloc[[i]])[0], 2))
            actual = float(history_df[
                history_df['TIMESTAMP'].dt.date == timestamps_hist.iloc[i].date()
            ]['VALUE'].iloc[0])

            history_output.append({
                "timestamp": ts,
                "actual": actual,
                "predicted": pred_hist
            })

        # FORECAST 30 HARI
        future = []
        base_history = history_df.copy().sort_values("TIMESTAMP").reset_index(drop=True)
        last_date = base_history["TIMESTAMP"].max()
        last_pred = None

        for i in range(1, 31):
            feats = generate_features_for_forecast(base_history, last_pred)
            feats_X = feats[feat_v].values.reshape(1, -1)

            pred = float(round(model_v.predict(feats_X)[0], 2))
            pred_date = (last_date + timedelta(days=i)).date().isoformat()

            future.append({
                "timestamp": pred_date,
                "predicted": pred
            })

            base_history = pd.concat([
                base_history,
                pd.DataFrame([{
                    "TIMESTAMP": last_date + timedelta(days=i),
                    "VALUE": pred
                }])
            ], ignore_index=True)

            last_pred = pred

        return {
            "history": history_output,
            "forecast_30_days": future
        }
    except HTTPException as he:
        raise he
    except Exception as e:
        tb = traceback.format_exc()
        raise HTTPException(status_code=500, detail={"error":str(e), "trace": tb})

@app.post("/forecast_temp_30")
async def forecast_temp_30(file: UploadFile = File(...)):
    if not model_temp_available:
        raise HTTPException(status_code=503, detail="Temperature model not available")
    try:
        contents = await file.read()
        df_raw = pd.read_csv(pd.io.common.BytesIO(contents))

        # Preprocess awal
        X_hist, timestamps_hist, history_df = preprocess_temp(df_raw)

        # --- HISTORY OUTPUT ---
        history_output = []
        for i in range(len(X_hist)):
            ts = timestamps_hist.iloc[i].date().isoformat()
            pred_hist = float(round(model_t.predict(X_hist.iloc[[i]])[0], 2))

            actual_row = history_df[
                history_df["TIMESTAMP"].dt.date == timestamps_hist.iloc[i].date()
            ]
            actual = float(actual_row["VALUE"].iloc[0])

            history_output.append({
                "timestamp": ts,
                "actual": actual,
                "predicted": pred_hist
            })

        # --- FORECAST 30 HARI ---
        future = []
        base_history = history_df.copy().sort_values("TIMESTAMP").reset_index(drop=True)
        last_pred = None

        for i in range(1, 31):
            feats = generate_features_for_forecast_temp(base_history, last_pred)
            pred = float(round(model_t.predict(feats)[0], 2))

            next_date = base_history["TIMESTAMP"].max() + timedelta(days=1)

            future.append({
                "timestamp": next_date.date().isoformat(),
                "predicted": pred
            })

            base_history = pd.concat([
                base_history,
                pd.DataFrame([{
                    "TIMESTAMP": next_date,
                    "VALUE": pred
                }])
            ], ignore_index=True)

            last_pred = pred

        return {
            "history": history_output,
            "forecast_30_days": future
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail={"error": str(e), "trace": traceback.format_exc()})




@app.get("/health")
async def health():
    return {"status":"ok","models":{"vibrasi":True,"temp":model_temp_available}}
