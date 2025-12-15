# backend/utils_vibrasi.py
import pandas as pd
import numpy as np

def preprocess_vibrasi(df_raw):
    """Preprocess raw vibration CSV into (X_df, timestamps, history_df).
    - df_raw: pandas DataFrame loaded from CSV (case-insensitive TIMESTAMP, VALUE)
    - returns:
        X_df: DataFrame of features (shape: n_rows x n_features)
        timestamps: Series of TIMESTAMP aligned with X_df (datetime)
        history_df: daily history DataFrame with TIMESTAMP and VALUE (for plotting)
    """
    df = df_raw.copy()

    # drop common unneeded columns
    kolom_hapus = ['UNIT','MESIN','EQUIPMENT','PARAMETER','SATUAN','TIMESTAMP2','STATUS','BATAS_ATAS','INSERTDATE','TIPE']
    df = df.drop(columns=[c for c in kolom_hapus if c in df.columns], errors='ignore')

    # normalize column names if needed
    if 'TIMESTAMP' not in df.columns:
        for alt in ['timestamp','TimeStamp','time','Date','date']:
            if alt in df.columns:
                df.rename(columns={alt:'TIMESTAMP'}, inplace=True); break
    if 'VALUE' not in df.columns:
        for alt in ['value','Value','MEAS','measurement']:
            if alt in df.columns:
                df.rename(columns={alt:'VALUE'}, inplace=True); break

    if 'TIMESTAMP' not in df.columns or 'VALUE' not in df.columns:
        raise ValueError("CSV must contain TIMESTAMP and VALUE columns (case-insensitive).")

    df['TIMESTAMP'] = pd.to_datetime(df['TIMESTAMP'])
    df['VALUE'] = pd.to_numeric(df['VALUE'], errors='coerce')
    df = df.dropna(subset=['VALUE','TIMESTAMP'])

    # daily average
    df_daily = df.set_index('TIMESTAMP').resample('D')['VALUE'].mean().reset_index()
    df_daily['VALUE'] = df_daily['VALUE'].round(2)

    # smoothing MA7
    df_daily['MA7'] = df_daily['VALUE'].rolling(window=7).mean()

    # drop rows with NA (e.g., first 6 days due to MA7)
    df_clean = df_daily.dropna().copy()

    # lag features
    df_clean['lag1'] = df_clean['VALUE'].shift(1)
    df_clean['lag2'] = df_clean['VALUE'].shift(2)
    df_clean['lag7'] = df_clean['VALUE'].shift(7)
    df_clean['lag14'] = df_clean['VALUE'].shift(14)
   
    # time features
    df_clean['dayofweek'] = df_clean['TIMESTAMP'].dt.dayofweek
    df_clean['month'] = df_clean['TIMESTAMP'].dt.month

    # rolling features
    df_clean['rolling_mean_3'] = df_clean['VALUE'].rolling(window=3).mean()
    df_clean['rolling_std_7'] = df_clean['VALUE'].rolling(window=7).std()

    # final dropna
    df_clean = df_clean.dropna().reset_index(drop=True)

    fitur = [
        "MA7",
        "lag1", "lag2", "lag7", "lag14",
        "dayofweek", "month",
        "rolling_mean_3", "rolling_std_7"
        
    ]

    X = df_clean[fitur].copy()
    timestamps = df_clean['TIMESTAMP'].copy()
    history_df = df_daily[['TIMESTAMP','VALUE']].copy()

    return X, timestamps, history_df
