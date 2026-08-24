import streamlit as st
import pandas as pd
import plotly.express as px

# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------
st.set_page_config(
    page_title="Revenue & Profit Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ---------------------------------------------------------
# LOAD DATA
# ---------------------------------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("data.csv", parse_dates=["order_date"])

    # Calculate profit margin
    df["profit_margin"] = (
        df["profit"] / df["revenue"].replace(0, pd.NA)
    )

    return df


df = load_data()


# ---------------------------------------------------------
# HEADER
# ---------------------------------------------------------
st.title("📊 Revenue & Profit Decision Dashboard")

st.markdown(
    """
    ### Recurring Business Question

    **Which products and regions are driving revenue and profit,
    and where should I focus next?**

    Use the filters to identify high-performing markets, profitable
    categories and products that may require attention.
    """
)

st.divider()


# ---------------------------------------------------------
# SIDEBAR FILTERS
# ---------------------------------------------------------
st.sidebar.title("🎛️ Dashboard Filters")

st.sidebar.markdown(
    "Use these filters to focus the analysis on the period and "
    "business segments you want to investigate."
)

# Date filter
min_date = df["order_date"].min().date()
max_date = df["order_date"].max().date()

date_range = st.sidebar.date_input(
    "📅 Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Region filter
regions = st.sidebar.multiselect(
    "🌍 Region",
    options=sorted(df["region"].unique()),
    default=sorted(df["region"].unique())
)

# Category filter
categories = st.sidebar.multiselect(
    "📦 Category",
    options=sorted(df["category"].unique()),
    default=sorted(df["category"].unique())
)


# ---------------------------------------------------------
# APPLY FILTERS
# ---------------------------------------------------------
if len(date_range) == 2:

    start_date = date_range[0]
    end_date = date_range[1]

else:

    start_date = min_date
    end_date = max_date


filtered = df[
    (df["order_date"].dt.date >= start_date)
    & (df["order_date"].dt.date <= end_date)
    & (df["region"].isin(regions))
    & (df["category"].isin(categories))
].copy()


# ---------------------------------------------------------
# EMPTY DATA CHECK
# ---------------------------------------------------------
if filtered.empty:

    st.warning(
        "⚠️ No records match the selected filters. "
        "Please expand the date range or select additional regions/categories."
    )

    st.stop()


# ---------------------------------------------------------
# KPI CALCULATIONS
# ---------------------------------------------------------
total_revenue = filtered["revenue"].sum()
total_profit = filtered["profit"].sum()
total_units = filtered["units"].sum()

profit_margin = (
    total_profit / total_revenue
    if total_revenue != 0
    else 0
)


# ---------------------------------------------------------
# KPI CARDS
# ---------------------------------------------------------
st.subheader("📌 Key Performance Indicators")

col1, col2, col3, col4 = st.columns(4)

with col1:

    st.metric(
        label="💰 Revenue",
        value=f"₹{total_revenue:,.0f}"
    )

with col2:

    st.metric(
        label="📈 Profit",
        value=f"₹{total_profit:,.0f}"
    )

with col3:

    st.metric(
        label="📊 Profit Margin",
        value=f"{profit_margin:.1%}"
    )

with col4:

    st.metric(
        label="📦 Units Sold",
        value=f"{total_units:,}"
    )


st.divider()


# ---------------------------------------------------------
# MONTHLY PERFORMANCE
# ---------------------------------------------------------
st.subheader("📈 Revenue & Profit Trend")

monthly = (
    filtered
    .assign(
        month=filtered["order_date"]
        .dt.to_period("M")
        .dt.to_timestamp()
    )
    .groupby("month", as_index=False)
    [["revenue", "profit"]]
    .sum()
)

fig_trend = px.line(
    monthly,
    x="month",
    y=["revenue", "profit"],
    markers=True,
    labels={
        "month": "Month",
        "value": "Amount (₹)",
        "variable": "Metric"
    }
)

fig_trend.update_layout(
    legend_title_text="",
    hovermode="x unified"
)

st.plotly_chart(
    fig_trend,
    use_container_width=True
)


# ---------------------------------------------------------
# REGION + CATEGORY ANALYSIS
# ---------------------------------------------------------
left_column, right_column = st.columns(2)


# ---------------------------------------------------------
# REGION
# ---------------------------------------------------------
region_performance = (
    filtered
    .groupby("region", as_index=False)
    .agg(
        revenue=("revenue", "sum"),
        profit=("profit", "sum"),
        units=("units", "sum")
    )
)

region_performance["margin"] = (
    region_performance["profit"]
    / region_performance["revenue"]
)

region_performance = region_performance.sort_values(
    "revenue",
    ascending=False
)


with left_column:

    st.subheader("🌍 Revenue by Region")

    fig_region = px.bar(
        region_performance,
        x="region",
        y="revenue",
        text_auto=".2s",
        labels={
            "region": "Region",
            "revenue": "Revenue (₹)"
        }
    )

    st.plotly_chart(
        fig_region,
        use_container_width=True
    )


# ---------------------------------------------------------
# CATEGORY
# ---------------------------------------------------------
category_performance = (
    filtered
    .groupby("category", as_index=False)
    .agg(
        revenue=("revenue", "sum"),
        profit=("profit", "sum"),
        units=("units", "sum")
    )
)

category_performance["margin"] = (
    category_performance["profit"]
    / category_performance["revenue"]
)

category_performance = category_performance.sort_values(
    "profit",
    ascending=False
)


with right_column:

    st.subheader("📦 Profit by Category")

    fig_category = px.bar(
        category_performance,
        x="category",
        y="profit",
        text_auto=".2s",
        labels={
            "category": "Category",
            "profit": "Profit (₹)"
        }
    )

    st.plotly_chart(
        fig_category,
        use_container_width=True
    )


# ---------------------------------------------------------
# TOP PRODUCTS
# ---------------------------------------------------------
st.subheader("🏆 Top Products by Revenue")

product_performance = (
    filtered
    .groupby("product", as_index=False)
    .agg(
        revenue=("revenue", "sum"),
        profit=("profit", "sum"),
        units=("units", "sum")
    )
)

product_performance["margin"] = (
    product_performance["profit"]
    / product_performance["revenue"]
)

top_products = (
    product_performance
    .sort_values("revenue", ascending=False)
    .head(10)
)


fig_products = px.bar(
    top_products.sort_values("revenue"),
    x="revenue",
    y="product",
    orientation="h",
    text_auto=".2s",
    labels={
        "revenue": "Revenue (₹)",
        "product": "Product"
    }
)

st.plotly_chart(
    fig_products,
    use_container_width=True
)


# ---------------------------------------------------------
# DECISION SUMMARY
# ---------------------------------------------------------
st.divider()

st.subheader("🎯 Decision Summary")


best_region = region_performance.iloc[0]

best_category = category_performance.iloc[0]

lowest_margin_product = (
    product_performance
    .sort_values("margin")
    .iloc[0]
)


summary_col1, summary_col2, summary_col3 = st.columns(3)


with summary_col1:

    st.info(
        f"""
        **🌍 Focus Region**

        **{best_region['region']}**

        Revenue:
        ₹{best_region['revenue']:,.0f}

        Profit Margin:
        {best_region['margin']:.1%}
        """
    )


with summary_col2:

    st.success(
        f"""
        **📦 Leading Category**

        **{best_category['category']}**

        Revenue:
        ₹{best_category['revenue']:,.0f}

        Profit:
        ₹{best_category['profit']:,.0f}
        """
    )


with summary_col3:

    st.warning(
        f"""
        **⚠️ Watchlist Product**

        **{lowest_margin_product['product']}**

        Margin:
        {lowest_margin_product['margin']:.1%}

        Review pricing, discount or cost.
        """
    )


st.markdown(
    """
    ### Recommended Action

    Prioritize the strongest-performing region and category while
    reviewing low-margin products before increasing their sales volume.
    """
)


# ---------------------------------------------------------
# FILTERED DATA
# ---------------------------------------------------------
with st.expander("🔎 View Filtered Data"):

    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True
    )


# ---------------------------------------------------------
# DOWNLOAD
# ---------------------------------------------------------
csv_data = filtered.to_csv(index=False).encode("utf-8")

st.download_button(
    label="⬇️ Download Filtered Data",
    data=csv_data,
    file_name="filtered_dashboard_data.csv",
    mime="text/csv"
)


# ---------------------------------------------------------
# FOOTER
# ---------------------------------------------------------
st.divider()

st.caption(
    "Interactive Analytics Dashboard | "
    "Python • Pandas • Plotly • Streamlit"
)