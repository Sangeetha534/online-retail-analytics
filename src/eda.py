import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

def monthly_revenue(df: pd.DataFrame) -> pd.DataFrame:
    # Group by Year-Month using InvoiceDate
    ts = (df
          .set_index("InvoiceDate")["Revenue"]
          .resample("MS").sum()
          .reset_index())
    ts["Month"] = ts["InvoiceDate"].dt.to_period("M").astype(str)
    return ts[["Month", "Revenue"]]

def top_products(df: pd.DataFrame, k: int = 10) -> pd.DataFrame:
    prod = (df.groupby("Description", dropna=False)["Revenue"]
              .sum()
              .reset_index()
              .sort_values("Revenue", ascending=False)
              .head(k))
    return prod

def top_countries(df: pd.DataFrame, k: int = 10) -> pd.DataFrame:
    ctry = (df.groupby("Country")["Revenue"]
              .sum()
              .reset_index()
              .sort_values("Revenue", ascending=False)
              .head(k))
    return ctry

def dow_hour_heatmap(df: pd.DataFrame) -> pd.DataFrame:
    # Pivot of revenue by DayOfWeek vs Hour
    df["WeekdayNum"] = df["InvoiceDate"].dt.weekday  # Monday=0
    pivot = (df
             .groupby(["WeekdayNum", "Hour"])["Revenue"]
             .sum()
             .reset_index())
    heat = pivot.pivot(index="WeekdayNum", columns="Hour", values="Revenue").fillna(0.0)
    # Reindex to 0..6 and 0..23
    heat = heat.reindex(index=range(7), columns=range(24), fill_value=0.0)
    return heat

def save_line_chart(df: pd.DataFrame, x: str, y: str, path: Path, title: str):
    plt.figure(figsize=(10, 5))
    plt.plot(df[x], df[y], marker="o")
    plt.title(title)
    plt.xlabel(x)
    plt.ylabel(y)
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()

def save_bar_chart(df: pd.DataFrame, x: str, y: str, path: Path, title: str):
    plt.figure(figsize=(10, 6))
    plt.bar(df[x], df[y])
    plt.title(title)
    plt.xlabel(x)
    plt.ylabel(y)
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()

def save_heatmap(mat: pd.DataFrame, path: Path, title: str):
    plt.figure(figsize=(12, 5))
    plt.imshow(mat.values, aspect="auto")
    plt.title(title)
    plt.xlabel("Hour of Day (0-23)")
    plt.ylabel("Day of Week (Mon=0 .. Sun=6)")
    plt.colorbar(label="Revenue")
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()

def main():
    parser = argparse.ArgumentParser(description="Generate EDA charts for Online Retail II.")
    parser.add_argument("--input", required=True, help="Path to cleaned parquet/csv")
    parser.add_argument("--outdir", required=True, help="Directory to save charts")
    args = parser.parse_args()

    path = Path(args.input)
    if path.suffix.lower() == ".parquet":
        df = pd.read_parquet(path)
    else:
        df = pd.read_csv(path, parse_dates=["InvoiceDate"])

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    # Ensure datetime
    if not np.issubdtype(df["InvoiceDate"].dtype, np.datetime64):
        df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")

    # 1) Monthly revenue
    mrev = monthly_revenue(df)
    save_line_chart(mrev, "Month", "Revenue", outdir/"monthly_revenue.png", "Monthly Revenue")

    # 2) Top products
    tprod = top_products(df, k=10)
    save_bar_chart(tprod, "Description", "Revenue", outdir/"top_products.png", "Top 10 Products by Revenue")

    # 3) Top countries
    tctry = top_countries(df, k=10)
    save_bar_chart(tctry, "Country", "Revenue", outdir/"top_countries.png", "Top 10 Countries by Revenue")

    # 4) DoW x Hour heatmap
    heat = dow_hour_heatmap(df)
    save_heatmap(heat, outdir/"dow_hour_heatmap.png", "Revenue by Day of Week × Hour")

    # KPIs
    kpis = {
        "total_revenue": float(df["Revenue"].sum()),
        "num_orders": int(df["InvoiceNo"].nunique()),
        "unique_customers": int(df["CustomerID"].nunique()),
        "avg_order_value": float(df.groupby("InvoiceNo")["Revenue"].sum().mean()),
    }
    with open(outdir.parent/"summary.json", "w") as f:
        json.dump(kpis, f, indent=2)

    print("EDA complete. Figures in:", outdir)

if __name__ == "__main__":
    main()
