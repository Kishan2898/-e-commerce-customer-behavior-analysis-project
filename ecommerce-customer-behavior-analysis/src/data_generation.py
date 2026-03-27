from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from utils import DATA_RAW_DIR, DATA_SAMPLE_DIR, ensure_directories, save_dataframe


@dataclass(frozen=True)
class Config:
    seed: int = 42
    customers: int = 2500
    products: int = 120
    sessions: int = 18000
    max_order_items: int = 3


INDIAN_CITIES = [
    ("Bengaluru", "Karnataka"),
    ("Mumbai", "Maharashtra"),
    ("Delhi", "Delhi"),
    ("Hyderabad", "Telangana"),
    ("Chennai", "Tamil Nadu"),
    ("Pune", "Maharashtra"),
    ("Kolkata", "West Bengal"),
    ("Ahmedabad", "Gujarat"),
    ("Jaipur", "Rajasthan"),
    ("Lucknow", "Uttar Pradesh"),
]

CATEGORIES = {
    "Electronics": ["Audio", "Mobile Accessories", "Wearables", "Smart Home"],
    "Fashion": ["Men", "Women", "Footwear", "Accessories"],
    "Home & Kitchen": ["Cookware", "Decor", "Storage", "Appliances"],
    "Beauty": ["Skincare", "Haircare", "Makeup", "Wellness"],
    "Sports": ["Fitness", "Outdoor", "Cycling", "Athleisure"],
    "Books": ["Fiction", "Non-Fiction", "Academic", "Children"],
}

BRANDS = {
    "Electronics": ["NovaTech", "Pulse", "Voltify", "EchoSphere"],
    "Fashion": ["UrbanThread", "LoomLab", "StrideCo", "Velvet Bay"],
    "Home & Kitchen": ["CasaOne", "Homescape", "DailyNest", "ChefGrid"],
    "Beauty": ["AuraLeaf", "GlowMint", "SilkRoot", "Pure Canvas"],
    "Sports": ["PeakMove", "ActiveForge", "TrailPulse", "SprintGrid"],
    "Books": ["PageCraft", "InkHouse", "ReadSphere", "MindLeaf"],
}


def generate_customers(rng: np.random.Generator, config: Config) -> pd.DataFrame:
    city_choices = rng.choice(len(INDIAN_CITIES), size=config.customers, replace=True)
    signup_dates = pd.to_datetime("2024-01-01") + pd.to_timedelta(
        rng.integers(0, 730, size=config.customers),
        unit="D",
    )

    return pd.DataFrame(
        {
            "customer_id": [f"CUST{index:05d}" for index in range(1, config.customers + 1)],
            "gender": rng.choice(["Female", "Male", "Non-Binary"], size=config.customers, p=[0.47, 0.49, 0.04]),
            "age": np.clip(rng.normal(33, 9, size=config.customers).round().astype(int), 18, 65),
            "city": [INDIAN_CITIES[idx][0] for idx in city_choices],
            "state": [INDIAN_CITIES[idx][1] for idx in city_choices],
            "signup_date": signup_dates,
            "acquisition_channel": rng.choice(
                ["Organic Search", "Paid Search", "Social Media", "Referral", "Affiliate", "Email"],
                size=config.customers,
                p=[0.25, 0.19, 0.22, 0.13, 0.08, 0.13],
            ),
        }
    )


def generate_products(rng: np.random.Generator, config: Config) -> pd.DataFrame:
    rows = []
    product_id = 1
    for category, subcategories in CATEGORIES.items():
        for subcategory in subcategories:
            for variant in range(1, 6):
                price_base = {
                    "Electronics": 2800,
                    "Fashion": 1200,
                    "Home & Kitchen": 1800,
                    "Beauty": 900,
                    "Sports": 1600,
                    "Books": 500,
                }[category]
                price = max(199, int(rng.normal(price_base, price_base * 0.25)))
                rows.append(
                    {
                        "product_id": f"PROD{product_id:04d}",
                        "product_name": f"{subcategory} {variant}",
                        "category": category,
                        "subcategory": subcategory,
                        "price": price,
                        "brand": rng.choice(BRANDS[category]),
                    }
                )
                product_id += 1

    return pd.DataFrame(rows).head(config.products)


def generate_sessions(rng: np.random.Generator, customers: pd.DataFrame, config: Config) -> pd.DataFrame:
    customer_weights = np.linspace(1.3, 0.7, len(customers))
    customer_weights = customer_weights / customer_weights.sum()
    sampled_customer_idx = rng.choice(customers.index, size=config.sessions, p=customer_weights)
    session_dates = pd.to_datetime("2025-01-01") + pd.to_timedelta(
        rng.integers(0, 365, size=config.sessions),
        unit="D",
    ) + pd.to_timedelta(rng.integers(0, 24 * 60, size=config.sessions), unit="m")

    pages_viewed = np.clip(rng.poisson(6, size=config.sessions) + 1, 1, 25)
    device_type = rng.choice(["Mobile", "Desktop", "Tablet"], size=config.sessions, p=[0.58, 0.34, 0.08])
    traffic_source = rng.choice(
        ["Organic Search", "Paid Search", "Social Media", "Referral", "Direct", "Email"],
        size=config.sessions,
        p=[0.27, 0.18, 0.21, 0.11, 0.13, 0.10],
    )

    intent_score = (
        (pages_viewed / 25)
        + np.where(device_type == "Desktop", 0.12, 0)
        + np.where(traffic_source == "Email", 0.18, 0)
        + np.where(traffic_source == "Social Media", -0.08, 0)
        + rng.normal(0, 0.08, size=config.sessions)
    )
    add_to_cart_prob = np.clip(0.12 + intent_score * 0.55, 0.04, 0.93)
    added_to_cart = rng.binomial(1, add_to_cart_prob)
    purchase_prob = np.clip(0.05 + intent_score * 0.45 + added_to_cart * 0.22, 0.02, 0.78)
    purchased = rng.binomial(1, purchase_prob)
    purchased = np.where(added_to_cart == 0, 0, purchased)

    sessions = pd.DataFrame(
        {
            "session_id": [f"SESS{index:06d}" for index in range(1, config.sessions + 1)],
            "customer_id": customers.loc[sampled_customer_idx, "customer_id"].to_numpy(),
            "session_start": session_dates,
            "device_type": device_type,
            "traffic_source": traffic_source,
            "pages_viewed": pages_viewed,
            "added_to_cart": added_to_cart,
            "purchased": purchased,
        }
    )
    return sessions.sort_values("session_start").reset_index(drop=True)


def generate_orders(
    rng: np.random.Generator,
    sessions: pd.DataFrame,
    products: pd.DataFrame,
    customers: pd.DataFrame,
    config: Config,
) -> pd.DataFrame:
    purchase_sessions = sessions[sessions["purchased"] == 1].copy()
    orders = []
    order_id_counter = 1
    product_weights = products["category"].map(
        {
            "Electronics": 1.3,
            "Fashion": 1.15,
            "Home & Kitchen": 1.05,
            "Beauty": 0.9,
            "Sports": 0.95,
            "Books": 0.8,
        }
    ).to_numpy()
    product_weights = product_weights / product_weights.sum()
    product_lookup = products.set_index("product_id")
    signup_lookup = customers.set_index("customer_id")["signup_date"]

    for session in purchase_sessions.itertuples(index=False):
        item_count = int(rng.integers(1, config.max_order_items + 1))
        chosen_products = rng.choice(products["product_id"], size=item_count, replace=False, p=product_weights)
        session_discount = float(np.round(np.clip(rng.normal(0.08, 0.06), 0, 0.30), 2))
        order_date = pd.to_datetime(session.session_start) + pd.to_timedelta(int(rng.integers(5, 180)), unit="m")

        recency_days = (order_date.normalize() - pd.to_datetime(signup_lookup.loc[session.customer_id])).days
        loyal_buyer = recency_days > 150
        if loyal_buyer and rng.random() < 0.18 and "Beauty" in product_lookup.loc[chosen_products, "category"].values:
            session_discount = max(0, session_discount - 0.04)

        for product_id in chosen_products:
            unit_price = float(product_lookup.loc[product_id, "price"])
            quantity = int(rng.choice([1, 2, 3], p=[0.75, 0.20, 0.05]))
            gross = unit_price * quantity
            total_amount = round(gross * (1 - session_discount), 2)
            orders.append(
                {
                    "order_id": f"ORD{order_id_counter:06d}",
                    "customer_id": session.customer_id,
                    "product_id": product_id,
                    "quantity": quantity,
                    "order_date": order_date,
                    "payment_method": rng.choice(
                        ["UPI", "Credit Card", "Debit Card", "Wallet", "Cash on Delivery"],
                        p=[0.36, 0.24, 0.18, 0.10, 0.12],
                    ),
                    "order_status": rng.choice(
                        ["Delivered", "Delivered", "Delivered", "Cancelled", "Returned"],
                        p=[0.72, 0.12, 0.08, 0.05, 0.03],
                    ),
                    "discount": session_discount,
                    "total_amount": total_amount,
                }
            )
            order_id_counter += 1

    return pd.DataFrame(orders).sort_values("order_date").reset_index(drop=True)


def generate_cart_events(rng: np.random.Generator, sessions: pd.DataFrame, products: pd.DataFrame) -> pd.DataFrame:
    events = []
    event_id = 1
    sample_products = products["product_id"].to_numpy()

    for session in sessions.itertuples(index=False):
        base_time = pd.to_datetime(session.session_start)
        viewed_product = rng.choice(sample_products)
        events.append(
            {
                "event_id": f"EVT{event_id:07d}",
                "customer_id": session.customer_id,
                "product_id": viewed_product,
                "event_type": "view",
                "event_time": base_time,
            }
        )
        event_id += 1

        if session.added_to_cart == 1:
            cart_time = base_time + pd.to_timedelta(int(rng.integers(1, 20)), unit="m")
            cart_product = rng.choice(sample_products)
            events.append(
                {
                    "event_id": f"EVT{event_id:07d}",
                    "customer_id": session.customer_id,
                    "product_id": cart_product,
                    "event_type": "add_to_cart",
                    "event_time": cart_time,
                }
            )
            event_id += 1

            if session.purchased == 1:
                purchase_time = cart_time + pd.to_timedelta(int(rng.integers(2, 40)), unit="m")
                events.append(
                    {
                        "event_id": f"EVT{event_id:07d}",
                        "customer_id": session.customer_id,
                        "product_id": cart_product,
                        "event_type": "purchase",
                        "event_time": purchase_time,
                    }
                )
                event_id += 1
            elif rng.random() < 0.38:
                abandon_time = cart_time + pd.to_timedelta(int(rng.integers(10, 90)), unit="m")
                events.append(
                    {
                        "event_id": f"EVT{event_id:07d}",
                        "customer_id": session.customer_id,
                        "product_id": cart_product,
                        "event_type": "remove_from_cart",
                        "event_time": abandon_time,
                    }
                )
                event_id += 1

    return pd.DataFrame(events).sort_values("event_time").reset_index(drop=True)


def export_sample_data(*tables: pd.DataFrame) -> None:
    names = ["customers", "products", "sessions", "orders", "cart_events"]
    for name, table in zip(names, tables):
        save_dataframe(table.head(200), DATA_SAMPLE_DIR / f"{name}_sample.csv")


def main() -> None:
    ensure_directories()
    config = Config()
    rng = np.random.default_rng(config.seed)

    customers = generate_customers(rng, config)
    products = generate_products(rng, config)
    sessions = generate_sessions(rng, customers, config)
    orders = generate_orders(rng, sessions, products, customers, config)
    cart_events = generate_cart_events(rng, sessions, products)

    tables = {
        "customers": customers,
        "products": products,
        "sessions": sessions,
        "orders": orders,
        "cart_events": cart_events,
    }

    for name, table in tables.items():
        save_dataframe(table, DATA_RAW_DIR / f"{name}.csv")

    export_sample_data(customers, products, sessions, orders, cart_events)
    print(f"Generated datasets in {Path(DATA_RAW_DIR)}")


if __name__ == "__main__":
    main()
