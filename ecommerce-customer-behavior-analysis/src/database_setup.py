from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

from utils import DATA_CLEAN_DIR, OUTPUTS_DIR, PROJECT_ROOT


DB_PATH = PROJECT_ROOT / "ecommerce_behavior.db"
SCHEMA_PATH = PROJECT_ROOT / "sql" / "schema.sql"
VIEWS_PATH = PROJECT_ROOT / "sql" / "views.sql"
QUERIES_PATH = PROJECT_ROOT / "sql" / "queries.sql"


def load_clean_tables() -> dict[str, pd.DataFrame]:
    return {
        "customers": pd.read_csv(DATA_CLEAN_DIR / "customers.csv", parse_dates=["signup_date"]),
        "products": pd.read_csv(DATA_CLEAN_DIR / "products.csv"),
        "sessions": pd.read_csv(DATA_CLEAN_DIR / "sessions.csv", parse_dates=["session_start"]),
        "orders": pd.read_csv(DATA_CLEAN_DIR / "orders.csv", parse_dates=["order_date"]),
        "cart_events": pd.read_csv(DATA_CLEAN_DIR / "cart_events.csv", parse_dates=["event_time"]),
    }


def execute_script(connection: sqlite3.Connection, path: Path) -> None:
    connection.executescript(path.read_text(encoding="utf-8"))


def load_tables_to_sqlite(connection: sqlite3.Connection, tables: dict[str, pd.DataFrame]) -> None:
    for name, table in tables.items():
        table.to_sql(name, connection, if_exists="append", index=False)


def split_queries(sql_text: str) -> list[str]:
    chunks = [chunk.strip() for chunk in sql_text.split(";")]
    return [chunk for chunk in chunks if chunk and not chunk.startswith("--")]


def run_queries(connection: sqlite3.Connection) -> pd.DataFrame:
    raw_text = QUERIES_PATH.read_text(encoding="utf-8")
    named_queries: list[tuple[str, str]] = []
    current_label = "query"
    buffer: list[str] = []

    for line in raw_text.splitlines():
        stripped = line.strip()
        if stripped.startswith("--"):
            if buffer:
                named_queries.append((current_label, "\n".join(buffer).strip()))
                buffer = []
            current_label = stripped.replace("--", "", 1).strip().lower().replace(" ", "_")
        else:
            buffer.append(line)

    if buffer:
        named_queries.append((current_label, "\n".join(buffer).strip()))

    result_frames = []
    for label, query in named_queries:
        if not query:
            continue
        frame = pd.read_sql_query(query, connection)
        frame.insert(0, "query_name", label)
        result_frames.append(frame)

    return pd.concat(result_frames, ignore_index=True, sort=False) if result_frames else pd.DataFrame()


def build_database() -> None:
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    if DB_PATH.exists():
        DB_PATH.unlink()

    tables = load_clean_tables()
    with sqlite3.connect(DB_PATH) as connection:
        execute_script(connection, SCHEMA_PATH)
        load_tables_to_sqlite(connection, tables)
        execute_script(connection, VIEWS_PATH)
        query_results = run_queries(connection)
        query_results.to_csv(OUTPUTS_DIR / "sql_query_results.csv", index=False)

    print(f"SQLite database created at {DB_PATH}")


if __name__ == "__main__":
    build_database()
