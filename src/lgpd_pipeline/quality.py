"""Data quality checks. Every metric is computed from the data it receives."""

import pandas as pd


def completeness(df: pd.DataFrame) -> dict[str, float]:
    """Share of non-missing values per column (0.0 to 1.0)."""
    if len(df) == 0:
        return {column: 0.0 for column in df.columns}
    return {column: float(df[column].notna().mean()) for column in df.columns}


def uniqueness(df: pd.DataFrame, column: str) -> dict:
    """Duplicate statistics for one column, ignoring missing values.

    `duplicates` counts the rows that repeat a value already seen.
    """
    values = df[column].dropna()
    total = int(len(values))
    distinct = int(values.nunique())
    return {
        "column": column,
        "non_null": total,
        "distinct": distinct,
        "duplicates": total - distinct,
        "unique_ratio": distinct / total if total else 0.0,
    }


def validity(df: pd.DataFrame, column: str, validator) -> dict:
    """Share of non-missing values that pass `validator`."""
    values = df[column].dropna()
    total = int(len(values))
    valid = int(values.map(validator).sum())
    return {
        "column": column,
        "non_null": total,
        "valid": valid,
        "invalid": total - valid,
        "valid_ratio": valid / total if total else 0.0,
    }
