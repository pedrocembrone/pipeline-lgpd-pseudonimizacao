"""Read raw CSV, standardize types and formats, and store it in a raw SQLite layer."""

import re
import sqlite3
from pathlib import Path

import pandas as pd

RAW_TABLE = "raw_customers"


def is_missing(value: object) -> bool:
    """True for None, NaN and pandas' missing markers."""
    return value is None or (not isinstance(value, str) and bool(pd.isna(value)))


def _digits_only(value: object) -> str | None:
    if is_missing(value):
        return None
    digits = re.sub(r"\D", "", str(value))
    return digits or None


def _clean_text(value: object) -> str | None:
    if is_missing(value):
        return None
    text = " ".join(str(value).split())
    return text or None


def _lower(value: object) -> str | None:
    return None if is_missing(value) else str(value).lower()


def load_csv(path: Path) -> pd.DataFrame:
    """Read every column as text so nothing is silently converted on load."""
    return pd.read_csv(path, dtype=str)


def standardize(df: pd.DataFrame) -> pd.DataFrame:
    """Return a standardized copy: trimmed text, digit-only CPF/phone,
    trimmed upper-case RG (punctuation kept on purpose), lowercase e-mail,
    ISO birth dates and integer customer_id.
    Blank or unparseable values become missing."""
    out = df.copy()
    for column in ["name", "email", "city"]:
        out[column] = out[column].map(_clean_text)
    out["email"] = out["email"].map(_lower)
    out["cpf"] = out["cpf"].map(_digits_only)
    # RG is only trimmed and upper-cased, never stripped of punctuation: the
    # business rule says it must be typed without dots or hyphen, so a
    # formatted RG has to reach the validity check and be reported.
    out["rg"] = out["rg"].map(_clean_text).map(lambda v: None if is_missing(v) else v.upper())
    out["phone"] = out["phone"].map(_digits_only)
    dates = pd.to_datetime(out["birth_date"], errors="coerce", format="%Y-%m-%d")
    out["birth_date"] = dates.dt.strftime("%Y-%m-%d")
    out["customer_id"] = out["customer_id"].astype(int)
    return out


def write_table(df: pd.DataFrame, db_path: Path, table: str) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        df.to_sql(table, conn, if_exists="replace", index=False)


def read_table(db_path: Path, table: str) -> pd.DataFrame:
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(f"SELECT * FROM {table}", conn)
