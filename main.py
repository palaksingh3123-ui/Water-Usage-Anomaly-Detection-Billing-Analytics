from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sqlalchemy import create_engine, URL
import mysql.connector
from config import DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME

ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "data" / "water_usage.csv"
OUTPUT_DIR = ROOT / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

def clean_data():
    """Load, validate, clean and enrich the raw meter readings."""
    df = pd.read_csv(DATA_FILE)
    df.columns = df.columns.str.strip().str.lower()
    df["reading_date"] = pd.to_datetime(df["reading_date"], errors="coerce")
    df["usage_liters"] = pd.to_numeric(df["usage_liters"], errors="coerce")
    df = df.dropna(subset=["household_id", "reading_date", "usage_liters"])
    df = df.drop_duplicates(subset=["household_id", "reading_date"])
    df = df[df["usage_liters"] > 0].copy()
    df["day_name"] = df["reading_date"].dt.day_name()
    df["month"] = df["reading_date"].dt.strftime("%Y-%m")
    # Tiered illustrative tariff: first 200 L at Rs 0.02/L, next 200 at 0.03, balance at 0.05.
    def calculate_bill(liters):
        first = min(liters, 200) * 0.02
        second = min(max(liters - 200, 0), 200) * 0.03
        remaining = max(liters - 400, 0) * 0.05
        return round(first + second + remaining, 2)
    df["estimated_bill_rs"] = df["usage_liters"].apply(calculate_bill)

    # IQR anomaly rule is calculated separately for each household.
    bounds = df.groupby("household_id")["usage_liters"].agg(
        q1=lambda s: s.quantile(0.25),
        q3=lambda s: s.quantile(0.75)
    )
    bounds["iqr"] = bounds["q3"] - bounds["q1"]
    bounds["upper_limit"] = bounds["q3"] + 1.5 * bounds["iqr"]
    df = df.join(bounds["upper_limit"], on="household_id")
    df["is_anomaly"] = df["usage_liters"] > df["upper_limit"]
    df["anomaly_reason"] = np.where(
        df["is_anomaly"], "Usage above household IQR upper limit", "Normal"
    )
    return df.drop(columns=["q1"] if "q1" in df.columns else [])

def load_to_mysql(df):
    """Create the database if needed, then load cleaned data into MySQL."""
    conn = mysql.connector.connect(
        host=DB_HOST, port=DB_PORT, user=DB_USER, password=DB_PASSWORD
    )
    cursor = conn.cursor()
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}`")
    cursor.close()
    conn.close()

    url = URL.create(
        "mysql+mysqlconnector",
        username=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME
    )
    engine = create_engine(url)
    df.to_sql("daily_usage", con=engine, if_exists="replace", index=False)
    engine.dispose()
    print(f"Loaded {len(df):,} cleaned records into {DB_NAME}.daily_usage")

def create_outputs(df):
    summary = (df.groupby("area", as_index=False)
                 .agg(total_usage_liters=("usage_liters", "sum"),
                      average_daily_usage=("usage_liters", "mean"),
                      estimated_bill_rs=("estimated_bill_rs", "sum"),
                      anomaly_count=("is_anomaly", "sum")))
    summary.to_csv(OUTPUT_DIR / "area_summary.csv", index=False)

    anomalies = df[df["is_anomaly"]].sort_values("usage_liters", ascending=False)
    anomalies.to_csv(OUTPUT_DIR / "detected_anomalies.csv", index=False)

    daily = df.groupby("reading_date")["usage_liters"].sum()
    plt.figure(figsize=(10, 5))
    daily.plot()
    plt.title("Total Daily Water Consumption")
    plt.xlabel("Date")
    plt.ylabel("Usage (litres)")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "daily_usage_trend.png")
    plt.close()

    print("\\n--- PROJECT SUMMARY ---")
    print(f"Records analysed: {len(df):,}")
    print(f"Households: {df['household_id'].nunique()}")
    print(f"Total consumption: {df['usage_liters'].sum():,.0f} litres")
    print(f"Potential abnormal readings: {int(df['is_anomaly'].sum())}")
    print("\\nArea-wise summary:")
    print(summary.round(2).to_string(index=False))
    print(f"\\nOutput files saved in: {OUTPUT_DIR}")

if __name__ == "__main__":
    print("1/3 Cleaning and analysing the readings...")
    cleaned = clean_data()
    print("2/3 Loading cleaned records into MySQL...")
    load_to_mysql(cleaned)
    print("3/3 Creating reports...")
    create_outputs(cleaned)
