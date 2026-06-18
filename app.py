import streamlit as st
import pandas as pd
import numpy as np

# ---------------- CONFIG ----------------
st.set_page_config(page_title="E-commerce Dashboard", layout="wide")
st.title("🛒 E-commerce Analytics Dashboard")

# ---------------- DATA ----------------
@st.cache_data
def load_data():
    np.random.seed(42)

    n = 1000
    dates = pd.date_range(start="2023-01-01", periods=365)

    df = pd.DataFrame({
        "Order ID": np.arange(1, n+1),
        "Order Date": np.random.choice(dates, n),
        "Customer ID": np.random.randint(1000, 1100, n),
        "Region": np.random.choice(["East", "West", "North", "South"], n),
        "Category": np.random.choice(["Electronics", "Clothing", "Home"], n),
        "Segment": np.random.choice(["Consumer", "Corporate", "Home Office"], n),
        "Sales": np.random.randint(100, 3000, n),
        "Profit": np.random.randint(-200, 800, n),
        "Quantity": np.random.randint(1, 8, n),
        "Discount": np.round(np.random.uniform(0, 0.5, n), 2),
    })

    df["Order Date"] = pd.to_datetime(df["Order Date"])
    return df

df = load_data()

# ---------------- SIDEBAR ----------------
st.sidebar.header("🔍 Filters")

# DATE FILTER (SAFE FIX)
min_date = df["Order Date"].min()
max_date = df["Order Date"].max()

start_date = st.sidebar.date_input("Start Date", min_date)
end_date = st.sidebar.date_input("End Date", max_date)

df = df[(df["Order Date"] >= pd.to_datetime(start_date)) &
        (df["Order Date"] <= pd.to_datetime(end_date))]

# MULTI FILTERS (SAFE)
def safe_filter(column):
    options = df[column].unique().tolist()
    selected = st.sidebar.multiselect(column, options, default=options)
    return df[column].isin(selected)

df = df[
    safe_filter("Region") &
    safe_filter("Category") &
    safe_filter("Segment")
]

# ---------------- EMPTY CHECK ----------------
if df.empty:
    st.warning("⚠️ No data after applying filters. Please adjust filters.")
    st.stop()

# ---------------- KPIs ----------------
total_sales = df["Sales"].sum()
total_profit = df["Profit"].sum()
orders = df["Order ID"].nunique()
customers = df["Customer ID"].nunique()
aov = total_sales / orders if orders else 0

repeat_rate = (df["Customer ID"].value_counts() > 1).mean() * 100

# ---------------- KPI DISPLAY ----------------
c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("💰 Revenue", f"${total_sales:,.0f}")
c2.metric("📈 Profit", f"${total_profit:,.0f}")
c3.metric("🧾 Orders", orders)
c4.metric("👥 Customers", customers)
c5.metric("💵 AOV", f"${aov:,.2f}")

st.metric("🔁 Repeat Customer Rate", f"{repeat_rate:.1f}%")

# ---------------- SALES TREND ----------------
st.subheader("📈 Revenue Trend")

df["Month"] = df["Order Date"].dt.to_period("M")
monthly_sales = df.groupby("Month")["Sales"].sum()
monthly_sales.index = monthly_sales.index.astype(str)

st.line_chart(monthly_sales)

# ---------------- CATEGORY & REGION ----------------
col1, col2 = st.columns(2)

with col1:
    st.subheader("📦 Category Sales")
    st.bar_chart(df.groupby("Category")["Sales"].sum())

with col2:
    st.subheader("🌍 Region Sales")
    st.bar_chart(df.groupby("Region")["Sales"].sum())

# ---------------- TOP CUSTOMERS ----------------
st.subheader("👑 Top Customers")

top_customers = (
    df.groupby("Customer ID")["Sales"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

st.dataframe(top_customers)

# ---------------- SCATTER ----------------
st.subheader("📉 Profit vs Sales")
st.scatter_chart(df[["Sales", "Profit"]])

# ---------------- DISCOUNT IMPACT ----------------
# ---------------- DISCOUNT IMPACT (FIXED) ----------------
st.subheader("💸 Discount Impact")

# Create bins safely
df["Discount Bin"] = pd.cut(df["Discount"], bins=5)

# Convert to string (IMPORTANT FIX)
df["Discount Bin"] = df["Discount Bin"].astype(str)

discount_effect = df.groupby("Discount Bin")["Profit"].mean()

st.bar_chart(discount_effect)

# ---------------- DATA ----------------
with st.expander("📋 View Raw Data"):
    st.dataframe(df)