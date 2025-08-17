import argparse
import pandas as pd
import numpy as np
from pathlib import Path

def read_input(path: Path) -> pd.DataFrame:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {path}")

    if path.suffix.lower() == ".xlsx":
        # Expect two sheets
        xls = pd.ExcelFile(path)
        dfs = []
        for sheet in xls.sheet_names:
            df = pd.read_excel(xls, sheet_name=sheet)
            dfs.append(df)
        df = pd.concat(dfs, ignore_index=True)
    elif path.suffix.lower() == ".csv":
        df = pd.read_csv(path)
    else:
        raise ValueError("Unsupported input format. Use .xlsx or .csv")

    return df

def clean(df: pd.DataFrame) -> pd.DataFrame:
    # Standardize column names just in case
    df = df.rename(columns={
        "InvoiceNo": "InvoiceNo",
        "StockCode": "StockCode",
        "Description": "Description",
        "Quantity": "Quantity",
        "InvoiceDate": "InvoiceDate",
        "UnitPrice": "UnitPrice",
        "CustomerID": "CustomerID",
        "Country": "Country",
    })

    # Coerce dtypes
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")
    df["UnitPrice"] = pd.to_numeric(df["UnitPrice"], errors="coerce")

    # Drop canceled invoices (start with 'C')
    df = df[~df["InvoiceNo"].astype(str).str.startswith("C")]

    # Drop invalid rows
    df = df.dropna(subset=["InvoiceDate", "Quantity", "UnitPrice", "CustomerID"])
    df = df[(df["Quantity"] > 0) & (df["UnitPrice"] > 0)]

    # Compute revenue
    df["Revenue"] = df["Quantity"] * df["UnitPrice"]

    # Time features
    df["Year"] = df["InvoiceDate"].dt.year
    df["Month"] = df["InvoiceDate"].dt.to_period("M").astype(str)
    df["Day"] = df["InvoiceDate"].dt.date
    df["Weekday"] = df["InvoiceDate"].dt.day_name()
    df["Hour"] = df["InvoiceDate"].dt.hour

    # Basic string cleaning
    for col in ["Description", "Country", "StockCode"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()

    return df

def main():
    parser = argparse.ArgumentParser(description="Clean Online Retail II data.")
    parser.add_argument("--input", required=True, help="Path to input .xlsx or .csv")
    parser.add_argument("--output", required=True, help="Path to save cleaned parquet/csv")
    args = parser.parse_args()

    df = read_input(args.input)
    df = clean(df)

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.suffix.lower() == ".parquet":
        df.to_parquet(out, index=False)
    elif out.suffix.lower() == ".csv":
        df.to_csv(out, index=False)
    else:
        # default to parquet if no recognized suffix given
        out = out.with_suffix(".parquet")
        df.to_parquet(out, index=False)

    print(f"Saved cleaned data to: {out}")

if __name__ == "__main__":
    main()
