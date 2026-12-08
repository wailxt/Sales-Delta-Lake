from pathlib import Path
from typing import Optional

import pandas as pd
from deltalake import DeltaTable, write_deltalake


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DELTA_TABLE_PATH = PROJECT_ROOT / "data" / "delta_table"


def table_exists() -> bool:
    return (DELTA_TABLE_PATH / "_delta_log").is_dir()


def write_csv_table(df: pd.DataFrame) -> int:
    if df.empty:
        raise ValueError("The CSV file contains no data rows.")

    write_deltalake(
        str(DELTA_TABLE_PATH),
        df,
        mode="overwrite",
        schema_mode="overwrite",
    )

    return DeltaTable(str(DELTA_TABLE_PATH)).version()


def read_latest_table() -> tuple[pd.DataFrame, Optional[int]]:
    if not table_exists():
        return pd.DataFrame(), None

    table = DeltaTable(str(DELTA_TABLE_PATH))
    return table.to_pandas(), table.version()


def read_table_version(version: int) -> pd.DataFrame:
    if not table_exists():
        raise FileNotFoundError("No Delta table has been created yet.")

    table = DeltaTable(str(DELTA_TABLE_PATH), version=version)
    return table.to_pandas()


def get_history() -> tuple[pd.DataFrame, list[int]]:
    if not table_exists():
        return pd.DataFrame(), []

    table = DeltaTable(str(DELTA_TABLE_PATH))
    records = table.history()
    history_df = pd.DataFrame(records)

    if history_df.empty:
        return history_df, []

    if "timestamp" in history_df.columns:
        history_df["timestamp"] = pd.to_datetime(
            history_df["timestamp"],
            unit="ms",
            utc=True,
            errors="coerce",
        )

    history_df = history_df.sort_values("version", ascending=False)
    versions = sorted(history_df["version"].dropna().astype(int).tolist())
    return history_df, versions
