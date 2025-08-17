# Online Retail Sales Data Analytics Dashboard

Analyze the UCI **Online Retail II** dataset to discover sales trends, top products, key geographies, and customer segments (RFM). Includes:
- Data cleaning pipeline
- EDA (figures saved to `reports/figures/`)
- RFM analysis (customer segmentation)
- Interactive **Streamlit** dashboard

---

## 1) Project Structure
```
online-retail-analytics/
├── app/
│   └── dashboard.py
├── data/
│   ├── raw/            # put original dataset here
│   └── processed/      # cleaned data saved here
├── reports/
│   └── figures/        # EDA charts
├── src/
│   ├── data_cleaning.py
│   ├── eda.py
│   └── rfm.py
├── README.md
└── requirements.txt
```

---

## 2) Get the Dataset (UCI Online Retail II)
Dataset page: https://archive.ics.uci.edu/dataset/502/online+retail+ii

Download the Excel file (commonly named **`online_retail_II.xlsx`**). It contains **two sheets**:
- `Year 2009-2010`
- `Year 2010-2011`

> Place the downloaded file here: `data/raw/online_retail_II.xlsx`

> If you already have a CSV, place it as `data/raw/online_retail_II.csv`.

---

## 3) Set Up Environment
### Windows (PowerShell)
```powershell
cd online-retail-analytics
python -m venv .venv
.\.venv\Scripts\Activate
pip install --upgrade pip
pip install -r requirements.txt
```

### macOS / Linux
```bash
cd online-retail-analytics
python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

---

## 4) Run the Pipeline

### (A) Clean the Data
```bash
python src/data_cleaning.py   --input data/raw/online_retail_II.xlsx   --output data/processed/online_retail_clean.parquet
```
If you have CSV instead:
```bash
python src/data_cleaning.py   --input data/raw/online_retail_II.csv   --output data/processed/online_retail_clean.parquet
```

### (B) Generate EDA Figures + KPIs
```bash
python src/eda.py   --input data/processed/online_retail_clean.parquet   --outdir reports/figures
```

This will create:
- `monthly_revenue.png`
- `top_products.png`
- `top_countries.png`
- `dow_hour_heatmap.png`
- `reports/summary.json` (quick KPIs)

### (C) RFM Analysis
```bash
python src/rfm.py   --input data/processed/online_retail_clean.parquet   --output data/processed/rfm.csv
```

---

## 5) Launch the Streamlit Dashboard
```bash
streamlit run app/dashboard.py
```
Then open the URL shown in terminal (usually `http://localhost:8501`).

**Dashboard features:**
- Filters: date range, countries, product search
- KPIs: revenue, orders, AOV, unique customers
- Charts: monthly revenue, top products, country share, DoW × hour heatmap
- RFM segments summary & table

---

## 6) Notes & Tips
- Canceled invoices start with **`C`** → excluded during cleaning.
- We drop rows with non-positive quantities/prices and missing `CustomerID`.
- Revenue = `Quantity * UnitPrice`.
- If you face memory constraints, consider reading the Excel in chunks (per sheet first), or saving to Parquet and working from there (already handled).
- Modify thresholds and quantiles in `rfm.py` for different customer segmentation granularity.

---

## 7) Repro in One Go
If your file is at `data/raw/online_retail_II.xlsx`, you can simply run:

```bash
python src/data_cleaning.py --input data/raw/online_retail_II.xlsx --output data/processed/online_retail_clean.parquet
python src/eda.py --input data/processed/online_retail_clean.parquet --outdir reports/figures
python src/rfm.py --input data/processed/online_retail_clean.parquet --output data/processed/rfm.csv
streamlit run app/dashboard.py
```

Happy analyzing! 🎉
