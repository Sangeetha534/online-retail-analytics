import pandas as pd
import os

# Paths
RAW_DATA_PATH = "data/raw/online_retail_II.xlsx"
PROCESSED_DATA_PATH = "data/processed/online_retail_clean.csv"

# Load the dataset
print("📥 Loading dataset...")
df = pd.read_excel(RAW_DATA_PATH, sheet_name="Year 2009-2010")

# Basic cleaning
print("🧹 Cleaning data...")
df = df.dropna(subset=["Customer ID"])  # Drop rows with missing Customer IDs
df = df[df["Quantity"] > 0]             # Keep only positive quantities
df = df[df["Price"] > 0]                # Keep only positive prices

# Rename columns for consistency
df = df.rename(columns={
    "Invoice": "InvoiceNo",
    "StockCode": "StockCode",
    "Description": "Description",
    "Quantity": "Quantity",
    "InvoiceDate": "InvoiceDate",
    "Price": "UnitPrice",
    "Customer ID": "CustomerID",
    "Country": "Country"
})

# ✅ Add TotalPrice column
df["TotalPrice"] = df["Quantity"] * df["UnitPrice"]

# Ensure processed folder exists
os.makedirs("data/processed", exist_ok=True)

# Save cleaned data
df.to_csv(PROCESSED_DATA_PATH, index=False)
print(f"✅ Cleaned data with TotalPrice saved to {PROCESSED_DATA_PATH}")
