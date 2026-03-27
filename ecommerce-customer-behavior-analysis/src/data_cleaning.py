from __future__ import annotations

import pandas as pd

from utils import DATA_CLEAN_DIR, ensure_directories, load_tables, save_dataframe


def standardize_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [column.strip().lower() for column in df.columns]
    return df


def fix_datatypes(tables: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    tables["customers"]["signup_date"] = pd.to_datetime(tables["customers"]["signup_date"])
    tables["sessions"]["session_start"] = pd.to_datetime(tables["sessions"]["session_start"])
    tables["orders"]["order_date"] = pd.to_datetime(tables["orders"]["order_date"])
    tables["cart_events"]["event_time"] = pd.to_datetime(tables["cart_events"]["event_time"])
    return tables


def handle_missing_values(tables: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    tables["customers"]["gender"] = tables["customers"]["gender"].fillna("Unknown")
    tables["customers"]["acquisition_channel"] = tables["customers"]["acquisition_channel"].fillna("Unknown")
    tables["products"]["brand"] = tables["products"]["brand"].fillna("Unbranded")
    tables["orders"]["discount"] = tables["orders"]["discount"].fillna(0.0)
    return tables


def remove_duplicates(tables: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    for name, table in tables.items():
        tables[name] = table.drop_duplicates().reset_index(drop=True)
    return tables


def standardize_category_names(products: pd.DataFrame) -> pd.DataFrame:
    products = products.copy()
    products["category"] = products["category"].str.title()
    products["subcategory"] = products["subcategory"].str.title()
    return products


def detect_order_anomalies(orders: pd.DataFrame) -> pd.DataFrame:
    orders = orders.copy()
    lower = orders["total_amount"].quantile(0.01)
    upper = orders["total_amount"].quantile(0.99)
    orders["value_anomaly_flag"] = ((orders["total_amount"] < lower) | (orders["total_amount"] > upper)).astype(int)
    return orders


def validate_relationships(tables: dict[str, pd.DataFrame]) -> None:
    customer_ids = set(tables["customers"]["customer_id"])
    product_ids = set(tables["products"]["product_id"])

    assert set(tables["sessions"]["customer_id"]).issubset(customer_ids), "Invalid customer in sessions."
    assert set(tables["orders"]["customer_id"]).issubset(customer_ids), "Invalid customer in orders."
    assert set(tables["orders"]["product_id"]).issubset(product_ids), "Invalid product in orders."
    assert set(tables["cart_events"]["customer_id"]).issubset(customer_ids), "Invalid customer in cart_events."
    assert set(tables["cart_events"]["product_id"]).issubset(product_ids), "Invalid product in cart_events."


def clean_data() -> dict[str, pd.DataFrame]:
    ensure_directories()
    tables = {name: standardize_columns(df) for name, df in load_tables(cleaned=False).items()}
    tables = fix_datatypes(tables)
    tables = handle_missing_values(tables)
    tables = remove_duplicates(tables)
    tables["products"] = standardize_category_names(tables["products"])
    tables["orders"] = detect_order_anomalies(tables["orders"])
    validate_relationships(tables)

    for name, table in tables.items():
        save_dataframe(table, DATA_CLEAN_DIR / f"{name}.csv")

    return tables


if __name__ == "__main__":
    clean_data()
    print(f"Cleaned files saved to {DATA_CLEAN_DIR}")
