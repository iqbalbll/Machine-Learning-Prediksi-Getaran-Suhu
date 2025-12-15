# backend/utils_temp.py
import pandas as pd
import numpy as np

def preprocess_temp(df_raw):
    # Reuse same steps as vibrasi (adjust if temp sampling differs)
    df = df_raw.copy()

    # drop unneeded columns (same names possible)
    kolom_hapus = ['UNIT','MESIN','EQUIPMENT','PARAMETER','SATUAN','TIMESTAMP2','STATUS','BATAS_ATAS','INSERTDATE','TIPE']
    df = df.drop(columns=[c for c in kolom_hapus if c in df.columns], errors='ignore')

    if 'TIMESTAMP' not in df.columns:
        for alt in ['timestamp','TimeStamp','time','Date','date']:
            if alt in df.columns:
                df.rename(columns={alt:'TIMESTAMP'}, inplace=True); break
    if 'VALUE' not in df.columns:
        for alt in ['value','Value','TEMP','temperature']:
            if alt in df.columns:
                df.rename(columns={alt:'VALUE'}, inplace=True); break

    if 'TIMESTAMP' not in df.columns or 'VALUE' not in df.columns:
        raise ValueError("CSV must contain TIMESTAMP and VALUE columns (case-insensitive).")

    df['TIMESTAMP'] = pd.to_datetime(df['TIMESTAMP'])
    df['VALUE'] = pd.to_numeric(df['VALUE'], errors='coerce')
    df = df.dropna(subset=['VALUE','TIMESTAMP'])

    df_daily = df.set_index('TIMESTAMP').resample('D')['VALUE'].mean().reset_index()
    df_daily['VALUE'] = df_daily['VALUE'].round(2)

    df_daily['MA7'] = df_daily['VALUE'].rolling(window=7).mean()
    df_daily['log_MA7'] = np.log1p(df_daily['MA7'])

    df_clean = df_daily.dropna().copy()

    df_clean['lag1'] = df_clean['VALUE'].shift(1)
    df_clean['lag2'] = df_clean['VALUE'].shift(2)
    df_clean['lag7'] = df_clean['VALUE'].shift(7)
    df_clean['lag14'] = df_clean['VALUE'].shift(14)
    

    df_clean['dayofweek'] = df_clean['TIMESTAMP'].dt.dayofweek
    df_clean['month'] = df_clean['TIMESTAMP'].dt.month

    df_clean['rolling_mean_3'] = df_clean['VALUE'].rolling(window=3).mean()
    df_clean['rolling_std_7'] = df_clean['VALUE'].rolling(window=7).std()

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
