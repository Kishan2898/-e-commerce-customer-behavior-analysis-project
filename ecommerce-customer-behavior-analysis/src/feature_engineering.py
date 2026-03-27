from __future__ import annotations

import pandas as pd


def build_customer_features(
    customers: pd.DataFrame,
    sessions: pd.DataFrame,
    orders: pd.DataFrame,
    products: pd.DataFrame,
) -> pd.DataFrame:
    orders = orders.merge(products[["product_id", "category"]], on="product_id", how="left")
    delivered_orders = orders[orders["order_status"] == "Delivered"].copy()
    delivered_orders["order_date"] = pd.to_datetime(delivered_orders["order_date"])

    customer_orders = (
        delivered_orders.groupby("customer_id")
        .agg(
            orders_count=("order_id", "nunique"),
            total_revenue=("total_amount", "sum"),
            avg_order_value=("total_amount", "mean"),
            average_items_per_order=("quantity", "mean"),
            first_order_date=("order_date", "min"),
            last_order_date=("order_date", "max"),
            purchase_frequency=("order_id", "count"),
        )
        .reset_index()
    )

    category_repeat = (
        delivered_orders.groupby(["customer_id", "category"])["order_id"]
        .nunique()
        .reset_index(name="category_order_count")
    )
    category_repeat["repeat_flag"] = (category_repeat["category_order_count"] > 1).astype(int)
    category_repeat_score = (
        category_repeat.groupby("customer_id")["repeat_flag"].mean().reset_index(name="category_repeat_score")
    )

    session_summary = (
        sessions.groupby("customer_id")
        .agg(
            sessions_count=("session_id", "nunique"),
            total_pages_viewed=("pages_viewed", "sum"),
            carts_created=("added_to_cart", "sum"),
            purchases_from_sessions=("purchased", "sum"),
        )
        .reset_index()
    )

    features = customers.merge(customer_orders, on="customer_id", how="left").merge(
        session_summary,
        on="customer_id",
        how="left",
    )
    features = features.merge(category_repeat_score, on="customer_id", how="left")

    for column in [
        "orders_count",
        "total_revenue",
        "avg_order_value",
        "average_items_per_order",
        "purchase_frequency",
        "sessions_count",
        "total_pages_viewed",
        "carts_created",
        "purchases_from_sessions",
        "category_repeat_score",
    ]:
        features[column] = features[column].fillna(0)

    snapshot_date = delivered_orders["order_date"].max()
    features["days_since_signup"] = (snapshot_date - pd.to_datetime(features["signup_date"])).dt.days
    features["customer_lifetime_value"] = features["total_revenue"]
    features["customer_type"] = features["orders_count"].apply(
        lambda order_count: "Repeat" if order_count > 1 else ("New" if order_count == 1 else "Prospect")
    )
    return features


def build_order_features(orders: pd.DataFrame, customers: pd.DataFrame) -> pd.DataFrame:
    orders = orders.copy()
    orders["order_date"] = pd.to_datetime(orders["order_date"])
    orders["order_month"] = orders["order_date"].dt.to_period("M").dt.to_timestamp()
    orders["order_weekday"] = orders["order_date"].dt.day_name()

    order_sequence = orders.sort_values("order_date").groupby("customer_id").cumcount() + 1
    orders["customer_type"] = order_sequence.map(lambda index: "Repeat" if index > 1 else "New")

    signup_lookup = customers.set_index("customer_id")["signup_date"]
    orders["days_since_signup"] = (
        orders["order_date"].dt.normalize() - pd.to_datetime(orders["customer_id"].map(signup_lookup))
    ).dt.days
    return orders


def build_session_features(sessions: pd.DataFrame) -> pd.DataFrame:
    sessions = sessions.copy()
    sessions["session_start"] = pd.to_datetime(sessions["session_start"])
    sessions["session_month"] = sessions["session_start"].dt.to_period("M").dt.to_timestamp()
    sessions["cart_abandoned"] = ((sessions["added_to_cart"] == 1) & (sessions["purchased"] == 0)).astype(int)
    return sessions
