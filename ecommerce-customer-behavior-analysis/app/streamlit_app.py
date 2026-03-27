from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


BASE_DIR = Path(__file__).resolve().parents[1]
ORDERS_PATH = BASE_DIR / "outputs" / "orders_enriched.csv"
SESSIONS_PATH = BASE_DIR / "outputs" / "sessions_enriched.csv"
CUSTOMERS_PATH = BASE_DIR / "outputs" / "customer_features.csv"


@st.cache_data
def load_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    orders = pd.read_csv(ORDERS_PATH, parse_dates=["order_date", "order_month"])
    sessions = pd.read_csv(SESSIONS_PATH, parse_dates=["session_start", "session_month"])
    customers = pd.read_csv(CUSTOMERS_PATH, parse_dates=["signup_date", "first_order_date", "last_order_date"])
    return orders, sessions, customers


def apply_theme() -> None:
    st.markdown(
        """
        <style>
        .stApp {
            background:
                radial-gradient(circle at top right, rgba(230, 245, 255, 0.9), transparent 28%),
                radial-gradient(circle at left center, rgba(255, 239, 213, 0.8), transparent 24%),
                linear-gradient(180deg, #f7f5ef 0%, #fbfaf7 48%, #f2efe8 100%);
            color: #1d2a33;
        }
        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
        }
        .hero-panel {
            padding: 1.6rem 1.8rem;
            border-radius: 24px;
            background: linear-gradient(135deg, rgba(16, 56, 79, 0.97), rgba(31, 98, 118, 0.92));
            color: #f7f5ef;
            box-shadow: 0 24px 80px rgba(15, 39, 53, 0.18);
            margin-bottom: 1.2rem;
        }
        .hero-kicker {
            text-transform: uppercase;
            letter-spacing: 0.14em;
            font-size: 0.75rem;
            opacity: 0.78;
        }
        .insight-card {
            background: rgba(255, 255, 255, 0.82);
            border: 1px solid rgba(17, 52, 70, 0.08);
            border-radius: 20px;
            padding: 1rem 1.1rem;
            box-shadow: 0 10px 30px rgba(20, 45, 58, 0.08);
        }
        div[data-testid="metric-container"] {
            background: rgba(255, 255, 255, 0.8);
            border: 1px solid rgba(17, 52, 70, 0.09);
            padding: 0.9rem 1rem;
            border-radius: 18px;
            box-shadow: 0 10px 24px rgba(20, 45, 58, 0.07);
        }
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #16384a 0%, #285d67 100%);
        }
        section[data-testid="stSidebar"] * {
            color: #f8f5ee !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def build_kpi_cards(delivered: pd.DataFrame, sessions: pd.DataFrame, customers: pd.DataFrame) -> None:
    total_revenue = delivered["total_amount"].sum()
    total_orders = delivered["order_id"].nunique()
    aov = delivered.groupby("order_id")["total_amount"].sum().mean()
    conversion_rate = sessions["purchased"].mean()
    repeat_rate = (customers["customer_type"] == "Repeat").mean()

    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Revenue", f"INR {total_revenue:,.0f}")
    col2.metric("Orders", f"{total_orders:,}")
    col3.metric("AOV", f"INR {aov:,.0f}")
    col4.metric("Conversion", f"{conversion_rate:.1%}")
    col5.metric("Repeat Rate", f"{repeat_rate:.1%}")


def styled_plotly(fig: go.Figure) -> go.Figure:
    fig.update_layout(
        paper_bgcolor="rgba(255,255,255,0.65)",
        plot_bgcolor="rgba(255,255,255,0.1)",
        margin=dict(l=20, r=20, t=60, b=20),
        font=dict(color="#20333d"),
        title=dict(font=dict(size=18)),
    )
    return fig


def main() -> None:
    st.set_page_config(page_title="E-Commerce Customer Behavior Analysis", layout="wide")
    apply_theme()
    st.markdown(
        """
        <div class="hero-panel">
            <div class="hero-kicker">Portfolio Analytics Case Study</div>
            <h1 style="margin:0.3rem 0 0.5rem 0;">E-Commerce Customer Behavior Analysis</h1>
            <p style="margin:0; max-width: 760px;">
                A decision-focused dashboard built to show how acquisition quality, browsing behavior,
                cart friction, and product mix shape conversion and repeat revenue in an e-commerce business.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    orders, sessions, customers = load_data()
    delivered = orders[orders["order_status"] == "Delivered"].copy()

    st.sidebar.header("Filters")
    date_range = st.sidebar.date_input(
        "Order date range",
        value=(delivered["order_date"].min().date(), delivered["order_date"].max().date()),
    )
    category_filter = st.sidebar.multiselect("Category", sorted(delivered["category"].dropna().unique()))
    device_filter = st.sidebar.multiselect("Device", sorted(sessions["device_type"].dropna().unique()))
    channel_filter = st.sidebar.multiselect("Traffic source", sorted(sessions["traffic_source"].dropna().unique()))

    if len(date_range) == 2:
        start_date, end_date = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
        delivered = delivered[(delivered["order_date"] >= start_date) & (delivered["order_date"] <= end_date)]
        sessions = sessions[(sessions["session_start"] >= start_date) & (sessions["session_start"] <= end_date + pd.Timedelta(days=1))]

    if category_filter:
        delivered = delivered[delivered["category"].isin(category_filter)]
    if device_filter:
        sessions = sessions[sessions["device_type"].isin(device_filter)]
    if channel_filter:
        sessions = sessions[sessions["traffic_source"].isin(channel_filter)]
        delivered = delivered[delivered["acquisition_channel"].isin(channel_filter)]

    customer_ids = set(sessions["customer_id"])
    customers = customers[customers["customer_id"].isin(customer_ids)] if customer_ids else customers.iloc[0:0]

    build_kpi_cards(delivered, sessions, customers)

    monthly_revenue = delivered.groupby("order_month")["total_amount"].sum().reset_index(name="revenue")
    traffic_conversion = sessions.groupby("traffic_source")["purchased"].mean().reset_index(name="conversion_rate")
    category_revenue = delivered.groupby("category")["total_amount"].sum().reset_index(name="revenue")
    device_conversion = sessions.groupby("device_type")["purchased"].mean().reset_index(name="conversion_rate")
    top_products = (
        delivered.groupby("product_name")["total_amount"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index(name="revenue")
    )
    funnel = pd.DataFrame(
        {
            "stage": ["Sessions", "Added to Cart", "Purchased"],
            "count": [len(sessions), int(sessions["added_to_cart"].sum()), int(sessions["purchased"].sum())],
        }
    )
    repeat_split = customers["customer_type"].value_counts().reset_index()
    repeat_split.columns = ["customer_type", "customers"]
    state_revenue = delivered.groupby("state")["total_amount"].sum().sort_values(ascending=False).reset_index(name="revenue")

    best_channel = traffic_conversion.sort_values("conversion_rate", ascending=False).head(1)
    best_device = device_conversion.sort_values("conversion_rate", ascending=False).head(1)
    top_category = category_revenue.sort_values("revenue", ascending=False).head(1)

    insight_cols = st.columns(3)
    insight_cols[0].markdown(
        f"<div class='insight-card'><strong>Best Channel</strong><br>{best_channel.iloc[0]['traffic_source']} converts at {best_channel.iloc[0]['conversion_rate']:.1%}.</div>",
        unsafe_allow_html=True,
    )
    insight_cols[1].markdown(
        f"<div class='insight-card'><strong>Best Device</strong><br>{best_device.iloc[0]['device_type']} leads with {best_device.iloc[0]['conversion_rate']:.1%} conversion.</div>",
        unsafe_allow_html=True,
    )
    insight_cols[2].markdown(
        f"<div class='insight-card'><strong>Top Category</strong><br>{top_category.iloc[0]['category']} contributes INR {top_category.iloc[0]['revenue']:,.0f}.</div>",
        unsafe_allow_html=True,
    )

    left, right = st.columns(2)
    left.plotly_chart(
        styled_plotly(px.line(monthly_revenue, x="order_month", y="revenue", markers=True, title="Revenue Trend", color_discrete_sequence=["#0f6c78"])),
        use_container_width=True,
    )
    right.plotly_chart(
        styled_plotly(px.funnel(funnel, x="count", y="stage", title="Purchase Funnel", color="stage", color_discrete_sequence=["#0f6c78", "#ee9b00", "#ca6702"])),
        use_container_width=True,
    )

    left, right = st.columns(2)
    left.plotly_chart(
        styled_plotly(px.bar(category_revenue, x="category", y="revenue", title="Revenue by Category", color="category", color_discrete_sequence=px.colors.qualitative.Bold)),
        use_container_width=True,
    )
    right.plotly_chart(
        styled_plotly(px.bar(traffic_conversion, x="traffic_source", y="conversion_rate", title="Conversion by Traffic Source", color="traffic_source", color_discrete_sequence=px.colors.qualitative.Safe)),
        use_container_width=True,
    )

    left, right = st.columns(2)
    left.plotly_chart(
        styled_plotly(px.bar(repeat_split, x="customer_type", y="customers", color="customer_type", title="Customer Type Split", color_discrete_sequence=["#0f6c78", "#ca6702", "#94d2bd"])),
        use_container_width=True,
    )
    right.plotly_chart(
        styled_plotly(
            px.scatter(
                customers,
                x="sessions_count",
                y="customer_lifetime_value",
                color="customer_type",
                size="orders_count",
                hover_data=["customer_id", "acquisition_channel", "state"],
                title="Customer Segmentation",
                color_discrete_sequence=["#0f6c78", "#ca6702", "#94d2bd"],
            )
        ),
        use_container_width=True,
    )

    left, right = st.columns(2)
    left.plotly_chart(
        styled_plotly(px.bar(top_products, x="revenue", y="product_name", orientation="h", title="Top Products by Revenue", color="revenue", color_continuous_scale="Tealgrn")),
        use_container_width=True,
    )
    right.plotly_chart(
        styled_plotly(px.bar(device_conversion, x="device_type", y="conversion_rate", title="Conversion by Device", color="device_type", color_discrete_sequence=["#0f6c78", "#ee9b00", "#bb3e03"])),
        use_container_width=True,
    )

    st.plotly_chart(
        styled_plotly(px.bar(state_revenue, x="state", y="revenue", title="Geographic Revenue Performance", color="state", color_discrete_sequence=px.colors.qualitative.Vivid)),
        use_container_width=True,
    )


if __name__ == "__main__":
    main()
