import argparse
from pathlib import Path
import pandas as pd
import numpy as np

def compute_rfm(df: pd.DataFrame) -> pd.DataFrame:
    # Reference date as day after the last invoice date
    ref_date = df["InvoiceDate"].max() + pd.Timedelta(days=1)
    rfm = (df.groupby("CustomerID")
             .agg({
                 "InvoiceDate": lambda x: (ref_date - x.max()).days,
                 "InvoiceNo": "nunique",
                 "Revenue": "sum"
             })
             .rename(columns={
                 "InvoiceDate": "Recency",
                 "InvoiceNo": "Frequency",
                 "Revenue": "Monetary"
             })
          )
    # Scores using quintiles
    r_labels = [5,4,3,2,1]  # lower recency is better
    f_labels = [1,2,3,4,5]
    m_labels = [1,2,3,4,5]

    rfm["R_Score"] = pd.qcut(rfm["Recency"], 5, labels=r_labels)
    rfm["F_Score"] = pd.qcut(rfm["Frequency"].rank(method="first"), 5, labels=f_labels)
    rfm["M_Score"] = pd.qcut(rfm["Monetary"].rank(method="first"), 5, labels=m_labels)

    rfm["RFM_Score"] = rfm[["R_Score","F_Score","M_Score"]].astype(int).sum(axis=1)
    # Segment
    def segment(score):
        if score >= 13: return "Champions"
        if score >= 10: return "Loyal"
        if score >= 7:  return "Potential"
        return "At Risk"

    rfm["Segment"] = rfm["RFM_Score"].apply(segment)
    return rfm.reset_index()

def main():
    parser = argparse.ArgumentParser(description="Compute RFM segmentation.")
    parser.add_argument("--input", required=True, help="Path to cleaned parquet/csv")
    parser.add_argument("--output", required=True, help="Path to save rfm.csv")
    args = parser.parse_args()

    path = Path(args.input)
    if path.suffix.lower() == ".parquet":
        df = pd.read_parquet(path)
    else:
        df = pd.read_csv(path, parse_dates=["InvoiceDate"])

    rfm = compute_rfm(df)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    rfm.to_csv(out, index=False)
    print(f"Saved RFM to: {out}")

if __name__ == "__main__":
    main()
