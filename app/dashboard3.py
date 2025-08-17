
import streamlit as st
import pandas as pd
import plotly.express as px

# Load cleaned data
df = pd.read_csv("data/processed/online_retail_clean.csv")

# Ensure required columns exist
if "TotalPrice" not in df.columns:
    df["TotalPrice"] = df["Quantity"] * df["UnitPrice"]
if "InvoiceNo" not in df.columns and "Invoice" in df.columns:
    df.rename(columns={"Invoice": "InvoiceNo"}, inplace=True)

st.set_page_config(page_title="Online Retail Dashboard", layout="wide")

st.title("📊 Online Retail Analytics Dashboard")

# Sidebar filters
st.sidebar.header("Filters")
country_filter = st.sidebar.multiselect("Select Country", options=df["Country"].unique(), default=df["Country"].unique())
date_range = st.sidebar.date_input("Select Date Range", [df["InvoiceDate"].min(), df["InvoiceDate"].max()])

# Apply filters
filtered_df = df[(df["Country"].isin(country_filter)) & 
                 (df["InvoiceDate"] >= str(date_range[0])) & 
                 (df["InvoiceDate"] <= str(date_range[-1]))]

# KPIs
col1, col2, col3 = st.columns(3)
col1.metric("Total Revenue", f"${filtered_df['TotalPrice'].sum():,.2f}")
col2.metric("Total Orders", f"{filtered_df['InvoiceNo'].nunique():,}")
col3.metric("Unique Customers", f"{filtered_df['CustomerID'].nunique():,}")

st.markdown("---")

# Sales over time
st.subheader("📈 Sales Trend Over Time")
sales_trend = filtered_df.groupby("InvoiceDate")["TotalPrice"].sum().reset_index()
fig_trend = px.line(sales_trend, x="InvoiceDate", y="TotalPrice", title="Revenue Over Time")
st.plotly_chart(fig_trend, use_container_width=True)

# Top Products
st.subheader("🏆 Top 10 Products by Revenue")
top_products = filtered_df.groupby("Description")["TotalPrice"].sum().sort_values(ascending=False).head(10).reset_index()
fig_products = px.bar(top_products, x="TotalPrice", y="Description", orientation="h", title="Top Products by Revenue")
st.plotly_chart(fig_products, use_container_width=True)

# Country Contribution
st.subheader("🌍 Revenue Contribution by Country")
country_revenue = filtered_df.groupby("Country")["TotalPrice"].sum().reset_index()
fig_country = px.pie(country_revenue, values="TotalPrice", names="Country", title="Revenue Share by Country")
st.plotly_chart(fig_country, use_container_width=True)

# Download options
st.sidebar.subheader("Download Filtered Data")
csv = filtered_df.to_csv(index=False).encode("utf-8")
st.sidebar.download_button("Download CSV", data=csv, file_name="filtered_data.csv", mime="text/csv")
