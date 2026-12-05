"""Offline step: cut the huge raw file down to the two small files the app uses.

The full dataset (btcusd_1-min_data.csv, ~357 MB, 7.1 million rows) is too big for
GitHub and Streamlit Cloud, so we keep:

1. data/btc_1min_raw_2025_feb_apr.csv
   The RAW 1-minute rows for 1 Feb 2025 - 30 Apr 2025, untouched (Unix timestamps,
   original column names). The app cleans this file live in its "Data Prep" page.
   It contains the dataset's only gap (about 19 hours of missing minutes in March 2025),
   so the missing-data handling can be shown on real data.

2. data/btc_daily_full_history.csv
   The whole history (2012 - 2025) resampled to one row per day, for the long-term view.

Run:  python prepare_data.py
"""
import os
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "data", "raw", "btcusd_1-min_data.csv")
OUT_SUBSET = os.path.join(HERE, "data", "btc_1min_raw_2025_feb_apr.csv")
OUT_DAILY = os.path.join(HERE, "data", "btc_daily_full_history.csv")

START = pd.Timestamp("2025-02-01", tz="UTC")
END = pd.Timestamp("2025-05-01", tz="UTC")


def main():
    df = pd.read_csv(RAW)
    print(f"Loaded raw file: {df.shape[0]:,} rows x {df.shape[1]} columns")
    print("Missing values per column:", df.isna().sum().to_dict())

    # --- gaps in the minute grid
    step = df["Timestamp"].diff()
    gaps = df.loc[step > 60, "Timestamp"]
    for idx in gaps.index:
        a = pd.to_datetime(df.at[idx - 1, "Timestamp"], unit="s")
        b = pd.to_datetime(df.at[idx, "Timestamp"], unit="s")
        print(f"Gap: {a} -> {b}  ({(b - a).total_seconds() / 3600:.2f} h, {int(step[idx] / 60) - 1} missing minutes)")

    # --- 1. raw subset (filter on the numeric timestamp, keep original format)
    lo, hi = START.timestamp(), END.timestamp()
    sub = df[(df["Timestamp"] >= lo) & (df["Timestamp"] < hi)]
    sub.to_csv(OUT_SUBSET, index=False)
    print(f"Saved subset: {len(sub):,} rows -> {os.path.relpath(OUT_SUBSET, HERE)} "
          f"({os.path.getsize(OUT_SUBSET) / 1e6:.1f} MB)")

    # --- 2. daily full history
    df["Date"] = pd.to_datetime(df["Timestamp"], unit="s")
    daily = (df.set_index("Date")
               .resample("D")
               .agg({"Open": "first", "High": "max", "Low": "min", "Close": "last", "Volume": "sum"})
               .dropna(subset=["Close"]))
    daily.index.name = "Date"
    daily.round(2).to_csv(OUT_DAILY)
    print(f"Saved daily history: {len(daily):,} rows ({daily.index.min().date()} to {daily.index.max().date()}) "
          f"-> {os.path.relpath(OUT_DAILY, HERE)} ({os.path.getsize(OUT_DAILY) / 1e6:.2f} MB)")


if __name__ == "__main__":
    main()
