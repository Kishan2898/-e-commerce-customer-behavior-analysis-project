from __future__ import annotations

from pathlib import Path
from typing import Dict

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_RAW_DIR = PROJECT_ROOT / "data" / "raw"
DATA_CLEAN_DIR = PROJECT_ROOT / "data" / "cleaned"
DATA_SAMPLE_DIR = PROJECT_ROOT / "data" / "sample_data"
DASHBOARD_DIR = PROJECT_ROOT / "dashboard"
OUTPUTS_DIR = PROJECT_ROOT / "outputs"
FIGURES_DIR = OUTPUTS_DIR / "figures"
REPORTS_DIR = PROJECT_ROOT / "reports"


def ensure_directories() -> None:
    for directory in [
        DATA_RAW_DIR,
        DATA_CLEAN_DIR,
        DATA_SAMPLE_DIR,
        DASHBOARD_DIR,
        OUTPUTS_DIR,
        FIGURES_DIR,
        REPORTS_DIR,
    ]:
        directory.mkdir(parents=True, exist_ok=True)


def load_csv_table(name: str, cleaned: bool = False) -> pd.DataFrame:
    base_dir = DATA_CLEAN_DIR if cleaned else DATA_RAW_DIR
    return pd.read_csv(base_dir / f"{name}.csv")


def load_tables(cleaned: bool = False) -> Dict[str, pd.DataFrame]:
    table_names = ["customers", "products", "sessions", "orders", "cart_events"]
    return {name: load_csv_table(name, cleaned=cleaned) for name in table_names}


def save_dataframe(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)


def to_month_start(series: pd.Series) -> pd.Series:
    return pd.to_datetime(series).dt.to_period("M").dt.to_timestamp()
