# backend/utils_temp.py

import pandas as pd
import numpy as np

# Fitur yang digunakan model suhu (harus sama persis dengan training)
MODEL_FEATURES_TEMP = [
    'dayofweek', 'month', 'year',
    'lag_1', 'lag_2', 'lag_3', 'lag_7', 'lag_14',
    'rolling_mean_7', 'rolling_std_7', 'rolling_mean_3',
    'diff_1', 'diff_7'
]


# -----------------------------
# 1. CLEAN RAW INPUT
# -----------------------------
def clean_raw_temp(df_raw: pd.DataFrame) -> pd.DataFrame:
    df = df_raw.copy()

    # Hapus kolom yang tidak digunakan
    kolom_hapus = [
        'UNIT','MESIN','EQUIPMENT','PARAMETER','SATUAN',
        'TIMESTAMP2','STATUS','BATAS_ATAS','INSERTDATE','TIPE'
    ]
    df = df.drop(columns=[c for c in kolom_hapus if c in df.columns], errors='ignore')

    # Normalisasi nama kolom
    if 'TIMESTAMP' not in df.columns:
        for alt in ['timestamp','Timestamp','time','date','Date']:
            if alt in df.columns:
                df.rename(columns={alt: 'TIMESTAMP'}, inplace=True)
                break

    if 'VALUE' not in df.columns:
        for alt in ['value','Value','temp','TEMP','temperature']:
            if alt in df.columns:
                df.rename(columns={alt: 'VALUE'}, inplace=True)
                break

    if 'TIMESTAMP' not in df.columns or 'VALUE' not in df.columns:
        raise ValueError("CSV harus memiliki kolom TIMESTAMP dan VALUE")

    df["TIMESTAMP"] = pd.to_datetime(df["TIMESTAMP"], errors="coerce")
    df["VALUE"] = pd.to_numeric(df["VALUE"], errors="coerce")

    df = df.dropna(subset=["TIMESTAMP", "VALUE"])

    # Set index
    df = df.set_index("TIMESTAMP")

    return df


# -----------------------------
# 2. RESAMPLE DAILY
# -----------------------------
def make_daily(df: pd.DataFrame) -> pd.DataFrame:
    df_daily = df.resample("D").mean().reset_index()
    return df_daily


# -----------------------------
# 3. FEATURE ENGINEERING
# -----------------------------
def build_temp_features(df_daily: pd.DataFrame) -> pd.DataFrame:
    df = df_daily.copy()

    # Date features
    df["day"] = df["TIMESTAMP"].dt.day
    df["dayofweek"] = df["TIMESTAMP"].dt.dayofweek
    df["month"] = df["TIMESTAMP"].dt.month
    df["year"] = df["TIMESTAMP"].dt.year

    # Lag features
    for lag in [1, 2, 3, 7, 14]:
        df[f"lag_{lag}"] = df["VALUE"].shift(lag)

    # Rolling
    df["rolling_mean_3"] = df["VALUE"].rolling(3).mean()
    df["rolling_mean_7"] = df["VALUE"].rolling(7).mean()
    df["rolling_std_7"] = df["VALUE"].rolling(7).std()

    # Differencing
    df["diff_1"] = df["VALUE"].diff(1)
    df["diff_7"] = df["VALUE"].diff(7)

    # Drop incomplete rows
    df = df.dropna().reset_index(drop=True)

    return df


# -----------------------------
# 4. FITUR FINAL SESUAI MODEL
# -----------------------------
def final_align_temp(df_features: pd.DataFrame) -> pd.DataFrame:
    df = df_features.copy()

    # Pastikan semua fitur ada
    for col in MODEL_FEATURES_TEMP:
        if col not in df.columns:
            df[col] = 0  # default fill value

    # Hanya ambil fitur yang digunakan model
    df = df[MODEL_FEATURES_TEMP]

    return df


# -----------------------------
# 5. PIPELINE UTAMA UNTUK BACKEND
# -----------------------------
def preprocess_temp(df_raw: pd.DataFrame):
    """
    Pipeline preprocessing lengkap:
    raw CSV → daily → features → final model-ready
    Sama seperti versi lama tapi 100% kompatibel dengan model baru.
    """

    df_clean = clean_raw_temp(df_raw)
    df_daily = make_daily(df_clean)

    # Untuk plotting & forecasting
    history_df = df_daily[["TIMESTAMP", "VALUE"]].copy()

    # Build fitur
    df_feat = build_temp_features(df_daily)

    # Siapkan fitur untuk model
    X = final_align_temp(df_feat)

    timestamps = df_feat["TIMESTAMP"]

    return X, timestamps, history_df
