import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Revenue & Profit Decision Dashboard",
    page_icon="📊",
    layout="wide",
)

@st.cache_data
def load_data():
    df = pd.read_csv("data.csv", parse_dates=["order_date"])
    df["profit_margin"] = df["profit"] / df["revenue"].replace(0, pd.NA)
    return df

df = load_data()

st.title("📊 Revenue & Profit Decision Dashboard")
st.subheader("Recurring question: Which products and regions are driving revenue and profit, and where should I focus next?")

st.markdown(
    "Use the filters to isolate a period, region, or category. "
    "The recommendation at the bottom updates with your selection."
)

# ---------------- Sidebar filters ----------------
st.sidebar.header("Filters")

min_date = df["order_date"].min().date()
max_date = df["order_date"].max().date()
date_range = st.sidebar.date_input(
    "Date range", value=(min_date, max_date), min_value=min_date, max_value=max_date
)

regions = st.sidebar.multiselect(
    "Region", sorted(df["region"].unique()), default=sorted(df["region"].unique())
)
categories = st.sidebar.multiselect(
    "Category", sorted(df["category"].unique()), default=sorted(df["category"].unique())
)

if len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

filtered = df[
    (df["order_date"].dt.date >= start_date)
    & (df["order_date"].dt.date <= end_date)
    & (df["region"].isin(regions))
    & (df["category"].isin(categories))
].copy()

if filtered.empty:
    st.warning("No records match these filters. Expand the date range or selections.")
    st.stop()

# ---------------- KPIs ----------------
revenue = filtered["revenue"].sum()
profit = filtered["profit"].sum()
units = filtered["units"].sum()
margin = profit / revenue if revenue else 0

c1, c2, c3, c4 = st.columns(4)
c1.metric("Revenue", f"₹{revenue:,.0f}")
c2.metric("Profit", f"₹{profit:,.0f}")
c3.metric("Profit Margin", f"{margin:.1%}")
c4.metric("Units Sold", f"{units:,}")

st.divider()

# ---------------- Trends ----------------
monthly = (
    filtered.assign(month=filtered["order_date"].dt.to_period("M").dt.to_timestamp())
    .groupby("month", as_index=False)[["revenue", "profit"]]
    .sum()
)

fig_trend = px.line(
    monthly,
    x="month",
    y=["revenue", "profit"],
    markers=True,
    title="Monthly Revenue and Profit",
    labels={"value": "Amount (₹)", "month": "Month", "variable": "Metric"},
)
fig_trend.update_layout(legend_title_text="")
st.plotly_chart(fig_trend, use_container_width=True)

# ---------------- Regional + category views ----------------
left, right = st.columns(2)

region_perf = (
    filtered.groupby("region", as_index=False)
    .agg(revenue=("revenue","sum"), profit=("profit","sum"), units=("units","sum"))
    .sort_values("revenue", ascending=False)
)
region_perf["margin"] = region_perf["profit"] / region_perf["revenue"]

with left:
    fig_region = px.bar(
        region_perf, x="region", y="revenue", color="profit",
        title="Revenue by Region",
        labels={"revenue": "Revenue (₹)", "profit": "Profit (₹)"}
    )
    st.plotly_chart(fig_region, use_container_width=True)

category_perf = (
    filtered.groupby("category", as_index=False)
    .agg(revenue=("revenue","sum"), profit=("profit","sum"), units=("units","sum"))
    .sort_values("revenue", ascending=False)
)
category_perf["margin"] = category_perf["profit"] / category_perf["revenue"]

with right:
    fig_cat = px.bar(
        category_perf, x="category", y="profit", color="margin",
        title="Profit by Category",
        labels={"profit": "Profit (₹)", "margin": "Profit Margin"}
    )
    st.plotly_chart(fig_cat, use_container_width=True)

# ---------------- Product decision view ----------------
product_perf = (
    filtered.groupby("product", as_index=False)
    .agg(revenue=("revenue","sum"), profit=("profit","sum"), units=("units","sum"))
    .sort_values("revenue", ascending=False)
)
product_perf["margin"] = product_perf["profit"] / product_perf["revenue"]

st.subheader("Top Products by Revenue")
top_products = product_perf.head(10)
fig_products = px.bar(
    top_products.sort_values("revenue"),
    x="revenue", y="product", orientation="h",
    color="margin",
    title="Top 10 Products",
    labels={"revenue": "Revenue (₹)", "margin": "Profit Margin"}
)
st.plotly_chart(fig_products, use_container_width=True)

# ---------------- Decision summary ----------------
best_region = region_perf.iloc[0]
best_category = category_perf.iloc[0]
low_margin_product = product_perf.sort_values("margin").iloc[0]

st.subheader("🎯 Decision summary")
st.markdown(
    f"""
**Focus:** **{best_region['region']}** is the strongest revenue region in the selected period, "
    f"with **₹{best_region['revenue']:,.0f} revenue** and **{best_region['margin']:.1%} margin**.

**Category:** **{best_category['category']}** contributes the most revenue among the selected categories.

**Watchlist:** **{low_margin_product['product']}** has the lowest product margin in the filtered set "
    f"({low_margin_product['margin']:.1%}). Review pricing, discounts, or cost before increasing its volume.

**Next action:** Prioritize the strongest region/category combination while investigating low-margin products.
"""
)

st.subheader("Filtered data")
csv = filtered.to_csv(index=False).encode("utf-8")
st.download_button(
    "⬇️ Download filtered CSV",
    data=csv,
    file_name="filtered_dashboard_data.csv",
    mime="text/csv",
)

st.caption("Demo dataset is synthetic and included only to make the project reproducible.")
