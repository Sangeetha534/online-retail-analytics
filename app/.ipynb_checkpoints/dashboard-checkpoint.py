import pandas as pd
import numpy as np
from pathlib import Path
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="Online Retail Analytics", layout="wide")

@st.cache_data
def load_data():
    p = Path("data/processed/online_retail_clean.parquet")
    if p.exists():
        df = pd.read_parquet(p)
    else:
        p_csv = Path("data/processed/online_retail_clean.csv")
        if p_csv.exists():
            df = pd.read_csv(p_csv, parse_dates=["InvoiceDate"])
        else:
            st.error("Cleaned data not found. Please run data_cleaning step first.")
            st.stop()

    if not np.issubdtype(df["InvoiceDate"].dtype, np.datetime64):
        df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")

    return df

@st.cache_data
def load_rfm():
    p = Path("data/processed/rfm.csv")
    if p.exists():
        return pd.read_csv(p)
    return None

df = load_data()
rfm = load_rfm()

st.title("🛍️ Online Retail Sales — Data Analytics Dashboard")

# Sidebar filters
min_date = df["InvoiceDate"].min().date()
max_date = df["InvoiceDate"].max().date()
date_range = st.sidebar.date_input("Date range", value=(min_date, max_date), min_value=min_date, max_value=max_date)
countries = st.sidebar.multiselect("Countries", options=sorted(df["Country"].unique()), default=None)
product_query = st.sidebar.text_input("Search product (contains)")

# Apply filters
mask = (df["InvoiceDate"].dt.date >= date_range[0]) & (df["InvoiceDate"].dt.date <= date_range[1])
if countries:
    mask &= df["Country"].isin(countries)
if product_query:
    mask &= df["Description"].str.contains(product_query, case=False, na=False)

fdf = df.loc[mask].copy()

# KPIs
orders = fdf["InvoiceNo"].nunique()
revenue = float(fdf["Revenue"].sum())
customers = fdf["CustomerID"].nunique()
aov = float(fdf.groupby("InvoiceNo")["Revenue"].sum().mean()) if orders > 0 else 0.0

c1, c2, c3, c4 = st.columns(4)
c1.metric("Revenue", f"£{revenue:,.0f}")
c2.metric("Orders", f"{orders:,}")
c3.metric("Unique Customers", f"{customers:,}")
c4.metric("Avg Order Value", f"£{aov:,.2f}")

st.markdown("---")

# Monthly revenue
mrev = (fdf
        .set_index("InvoiceDate")["Revenue"]
        .resample("MS").sum()
        .reset_index())
mrev["Month"] = mrev["InvoiceDate"].dt.to_period("M").astype(str)
fig1 = px.line(mrev, x="Month", y="Revenue", markers=True, title="Monthly Revenue")
st.plotly_chart(fig1, use_container_width=True)

# Top products
tprod = (fdf.groupby("Description")["Revenue"].sum()
            .reset_index()
            .sort_values("Revenue", ascending=False)
            .head(10))
fig2 = px.bar(tprod, x="Description", y="Revenue", title="Top 10 Products by Revenue")
st.plotly_chart(fig2, use_container_width=True)

# Top countries
tctry = (fdf.groupby("Country")["Revenue"].sum()
            .reset_index()
            .sort_values("Revenue", ascending=False)
            .head(10))
fig3 = px.bar(tctry, x="Country", y="Revenue", title="Top Countries by Revenue")
st.plotly_chart(fig3, use_container_width=True)

# DoW x Hour heatmap (on filtered set)
fdf["WeekdayNum"] = fdf["InvoiceDate"].dt.weekday
heat = (fdf.groupby(["WeekdayNum","Hour"])["Revenue"].sum().reset_index())
heat_pivot = heat.pivot(index="WeekdayNum", columns="Hour", values="Revenue").fillna(0.0)
heat_pivot = heat_pivot.reindex(index=range(7), columns=range(24), fill_value=0.0)
fig4 = px.imshow(heat_pivot, aspect="auto", title="Revenue by Day of Week × Hour", labels=dict(x="Hour", y="DayOfWeek", color="Revenue"))
st.plotly_chart(fig4, use_container_width=True)

st.markdown("---")

# RFM section
st.subheader("RFM Segmentation")
if rfm is None:
    st.info("Run the RFM step to see segments (`python src/rfm.py --input data/processed/online_retail_clean.parquet --output data/processed/rfm.csv`).")
else:
    seg_counts = rfm["Segment"].value_counts().reset_index()
    seg_counts.columns = ["Segment","Count"]
    fig5 = px.bar(seg_counts, x="Segment", y="Count", title="RFM Segment Counts")
    st.plotly_chart(fig5, use_container_width=True)
    st.dataframe(rfm.head(1000))
