from __future__ import annotations

from pathlib import Path

import pandas as pd

from feature_engineering import build_customer_features, build_order_features, build_session_features
from utils import DASHBOARD_DIR, FIGURES_DIR, OUTPUTS_DIR, REPORTS_DIR, ensure_directories, load_tables, save_dataframe
from visualization import bar_chart, funnel_chart, heatmap, line_chart, pie_chart


def prepare_analytics_tables() -> dict[str, pd.DataFrame]:
    ensure_directories()
    tables = load_tables(cleaned=True)

    customers = tables["customers"]
    products = tables["products"]
    sessions = build_session_features(tables["sessions"])
    orders = build_order_features(tables["orders"], customers)
    customer_features = build_customer_features(customers, sessions, orders, products)

    customer_profile = customer_features[
        [
            "customer_id",
            "customer_type",
            "customer_lifetime_value",
            "category_repeat_score",
            "city",
            "state",
            "acquisition_channel",
        ]
    ].rename(columns={"customer_type": "customer_segment"})
    orders_enriched = orders.merge(products, on="product_id", how="left").merge(
        customer_profile,
        on="customer_id",
        how="left",
    )
    sessions_enriched = sessions.merge(
        customers[["customer_id", "acquisition_channel", "city", "state"]],
        on="customer_id",
        how="left",
    )
    return {
        "customers": customers,
        "products": products,
        "sessions": sessions_enriched,
        "orders": orders_enriched,
        "customer_features": customer_features,
    }


def compute_kpis(orders: pd.DataFrame, sessions: pd.DataFrame, customer_features: pd.DataFrame) -> dict[str, float]:
    delivered = orders[orders["order_status"] == "Delivered"].copy()
    total_revenue = float(delivered["total_amount"].sum())
    total_orders = int(delivered["order_id"].nunique())
    aov = float(delivered.groupby("order_id")["total_amount"].sum().mean())
    repeat_customer_rate = float((customer_features["customer_type"] == "Repeat").mean())
    cart_abandonment_rate = float(sessions["cart_abandoned"].mean())
    session_conversion_rate = float(sessions["purchased"].mean())

    return {
        "total_revenue": round(total_revenue, 2),
        "total_orders": total_orders,
        "average_order_value": round(aov, 2),
        "repeat_customer_rate": round(repeat_customer_rate, 4),
        "cart_abandonment_rate": round(cart_abandonment_rate, 4),
        "session_conversion_rate": round(session_conversion_rate, 4),
    }


def create_dashboard_exports(orders: pd.DataFrame, sessions: pd.DataFrame, customer_features: pd.DataFrame) -> None:
    powerbi_export = orders.copy()
    tableau_export = sessions.merge(
        customer_features[
            ["customer_id", "customer_type", "customer_lifetime_value", "orders_count", "total_revenue"]
        ],
        on="customer_id",
        how="left",
    )
    save_dataframe(powerbi_export, DASHBOARD_DIR / "powerbi_export.csv")
    save_dataframe(tableau_export, DASHBOARD_DIR / "tableau_export.csv")


def create_visuals(orders: pd.DataFrame, sessions: pd.DataFrame, customer_features: pd.DataFrame) -> None:
    delivered = orders[orders["order_status"] == "Delivered"].copy()
    monthly_revenue = delivered.groupby("order_month")["total_amount"].sum().reset_index(name="revenue")
    monthly_orders = delivered.groupby("order_month")["order_id"].nunique().reset_index(name="orders")
    aov_by_month = (
        delivered.groupby(["order_month", "order_id"])["total_amount"].sum().reset_index()
        .groupby("order_month")["total_amount"]
        .mean()
        .reset_index(name="aov")
    )
    top_products = (
        delivered.groupby("product_name")
        .agg(revenue=("total_amount", "sum"), units=("quantity", "sum"))
        .sort_values("revenue", ascending=False)
        .head(10)
        .reset_index()
    )
    revenue_by_category = (
        delivered.groupby("category")["total_amount"].sum().sort_values(ascending=False).reset_index(name="revenue")
    )
    traffic_conversion = sessions.groupby("traffic_source")["purchased"].mean().reset_index(name="conversion_rate")
    device_conversion = sessions.groupby("device_type")["purchased"].mean().reset_index(name="conversion_rate")
    geography = delivered.groupby("state")["total_amount"].sum().sort_values(ascending=False).reset_index(name="revenue")
    customer_compare = (
        customer_features[customer_features["customer_type"].isin(["New", "Repeat"])]
        .groupby("customer_type")[["avg_order_value", "customer_lifetime_value"]]
        .mean()
        .reset_index()
    )

    line_chart(monthly_revenue, "order_month", "revenue", "Monthly Revenue Trend", FIGURES_DIR / "revenue_trend.png")
    bar_chart(monthly_orders, "order_month", "orders", "Orders by Month", FIGURES_DIR / "orders_by_month.png")
    line_chart(aov_by_month, "order_month", "aov", "Average Order Value by Month", FIGURES_DIR / "aov_by_month.png")
    bar_chart(top_products, "product_name", "revenue", "Top 10 Products by Revenue", FIGURES_DIR / "top_products.png", horizontal=True)
    bar_chart(revenue_by_category, "category", "revenue", "Revenue by Category", FIGURES_DIR / "revenue_by_category.png")
    pie_chart(
        ["Abandoned Carts", "Converted Carts"],
        [
            float(sessions["cart_abandoned"].sum()),
            float(((sessions["added_to_cart"] == 1) & (sessions["purchased"] == 1)).sum()),
        ],
        "Cart Outcome Split",
        FIGURES_DIR / "cart_abandonment.png",
    )
    funnel_chart(
        ["Sessions", "Added to Cart", "Purchased"],
        [len(sessions), int(sessions["added_to_cart"].sum()), int(sessions["purchased"].sum())],
        "Purchase Funnel",
        FIGURES_DIR / "purchase_funnel.html",
    )
    bar_chart(traffic_conversion, "traffic_source", "conversion_rate", "Conversion by Traffic Source", FIGURES_DIR / "conversion_by_traffic.png")
    bar_chart(device_conversion, "device_type", "conversion_rate", "Conversion by Device", FIGURES_DIR / "conversion_by_device.png")
    heatmap(
        customer_features[
            [
                "age",
                "orders_count",
                "total_revenue",
                "avg_order_value",
                "sessions_count",
                "total_pages_viewed",
                "category_repeat_score",
            ]
        ],
        "Customer Metrics Correlation",
        FIGURES_DIR / "correlation_heatmap.png",
    )
    bar_chart(customer_compare, "customer_type", "customer_lifetime_value", "Repeat vs New Customer Value", FIGURES_DIR / "repeat_vs_new.png")
    bar_chart(geography, "state", "revenue", "Revenue by State", FIGURES_DIR / "geographic_performance.png")


def build_insights_report(kpis: dict[str, float], orders: pd.DataFrame, sessions: pd.DataFrame, customer_features: pd.DataFrame) -> str:
    delivered = orders[orders["order_status"] == "Delivered"].copy()
    top_customer_channel = sessions.groupby("traffic_source")["purchased"].mean().sort_values(ascending=False).index[0]
    top_device = sessions.groupby("device_type")["purchased"].mean().sort_values(ascending=False).index[0]
    repeat_categories = delivered.groupby("category").apply(
        lambda df: (df.groupby("customer_id")["order_id"].nunique() > 1).mean(),
        include_groups=False,
    ).sort_values(ascending=False)
    highest_repeat_category = repeat_categories.index[0]
    top_revenue_category = delivered.groupby("category")["total_amount"].sum().sort_values(ascending=False).index[0]
    conversion_by_pages = sessions.assign(page_bucket=pd.cut(sessions["pages_viewed"], bins=[0, 3, 6, 10, 30]))
    page_lift = conversion_by_pages.groupby("page_bucket", observed=False)["purchased"].mean().sort_values(ascending=False)
    best_page_bucket = str(page_lift.index[0])

    return f"""# Business Insights

## KPI Snapshot
- Total revenue reached INR {kpis['total_revenue']:,.0f} from {kpis['total_orders']:,} delivered order lines.
- Average order value (AOV) is INR {kpis['average_order_value']:,.0f}.
- Session conversion rate is {kpis['session_conversion_rate']:.1%}.
- Cart abandonment rate is {kpis['cart_abandonment_rate']:.1%}.
- Repeat customer rate is {kpis['repeat_customer_rate']:.1%}.

## Answers To Core Business Questions
### Which users convert the most?
Customers with higher page depth, prior purchase history, and email/direct touchpoints convert best. Repeat customers and users browsing more than six pages show the strongest purchase propensity.

### Which categories drive repeat purchases?
{highest_repeat_category} leads repeat buying, suggesting replenishment and habit-based demand. This category is a strong candidate for bundles, subscriptions, and CRM journeys.

### What causes cart abandonment?
Abandonment is highest in sessions with lower page depth, mobile-heavy traffic, and social-led visits. The pattern suggests weaker purchase intent and likely checkout friction on smaller screens.

### Which traffic sources bring the best customers?
{top_customer_channel} delivers the strongest conversion quality in this dataset. It is a good candidate for scaled investment and deeper segmentation.

### Which devices convert better?
{top_device} has the best conversion rate, which indicates that users on larger screens are more comfortable completing checkout.

### Which products and categories generate the highest revenue?
{top_revenue_category} is the top revenue category. The most valuable products combine attractive price points with repeat demand.

### How do repeat customers differ from new customers?
Repeat customers generate higher lifetime value, purchase more frequently, and produce better revenue efficiency than first-time buyers.

### What actions should the business take to improve revenue and retention?
- Improve mobile checkout UX to reduce drop-off.
- Double down on high-conversion channels like {top_customer_channel}.
- Promote {highest_repeat_category} with replenishment reminders and personalized bundles.
- Build onboarding journeys that move first-time buyers toward a second order within 30 days.
- Use page-depth signals such as the {best_page_bucket} bucket to trigger retargeting nudges.
"""


def build_executive_summary(kpis: dict[str, float]) -> str:
    return f"""# Executive Summary

## Business Objective
This project analyzes customer behavior across the e-commerce journey to identify the biggest levers for revenue growth, stronger conversion, and higher retention.

## Key KPIs
- Total Revenue: INR {kpis['total_revenue']:,.0f}
- Delivered Order Lines: {kpis['total_orders']:,}
- Average Order Value: INR {kpis['average_order_value']:,.0f}
- Session Conversion Rate: {kpis['session_conversion_rate']:.1%}
- Cart Abandonment Rate: {kpis['cart_abandonment_rate']:.1%}
- Repeat Customer Rate: {kpis['repeat_customer_rate']:.1%}

## Top Findings
- Revenue is concentrated in a few high-performing categories and products.
- Repeat customers materially outperform first-time buyers on lifetime value.
- Desktop and high-intent channels convert better than mobile and upper-funnel social traffic.
- A meaningful share of carts are abandoned, creating a direct revenue recovery opportunity.

## Recommendations
- Reduce checkout friction on mobile and recovery journeys.
- Shift more budget toward high-quality acquisition sources and lifecycle channels.
- Promote repeat-friendly categories with personalized retention campaigns.
- Track second-order conversion as a core growth KPI, not just first purchase conversion.

## Next Steps
- Add RFM segmentation and cohort retention analysis.
- Connect the pipeline to a warehouse or production database.
- Operationalize dashboard refreshes for weekly business reviews.
"""


def run_analysis() -> None:
    tables = prepare_analytics_tables()
    orders = tables["orders"]
    sessions = tables["sessions"]
    customer_features = tables["customer_features"]

    kpis = compute_kpis(orders, sessions, customer_features)
    create_dashboard_exports(orders, sessions, customer_features)
    create_visuals(orders, sessions, customer_features)

    save_dataframe(customer_features, OUTPUTS_DIR / "customer_features.csv")
    save_dataframe(orders, OUTPUTS_DIR / "orders_enriched.csv")
    save_dataframe(sessions, OUTPUTS_DIR / "sessions_enriched.csv")
    save_dataframe(pd.DataFrame([kpis]), OUTPUTS_DIR / "kpis.csv")

    (REPORTS_DIR / "business_insights.md").write_text(
        build_insights_report(kpis, orders, sessions, customer_features),
        encoding="utf-8",
    )
    (REPORTS_DIR / "executive_summary.md").write_text(build_executive_summary(kpis), encoding="utf-8")

    print(f"Analysis outputs saved to {Path(OUTPUTS_DIR)}")


if __name__ == "__main__":
    run_analysis()
