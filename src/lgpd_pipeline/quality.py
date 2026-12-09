"""Data quality checks. Every metric is computed from the data it receives."""

from collections.abc import Callable

import pandas as pd

from lgpd_pipeline.rules import Rule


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


def validity(df: pd.DataFrame, column: str, validator: Callable[[object], bool]) -> dict:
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


def masking_rate(original: pd.DataFrame, protected: pd.DataFrame, rules: dict[str, Rule]) -> dict:
    """Share of non-missing sensitive values that were transformed.

    Sensitive columns are those whose rule is not "keep". A value counts as
    masked when the output differs from the original. The target is 1.0: any
    lower value means personal data leaked into the output.
    """
    per_column = {}
    total = masked = 0
    for column, rule in rules.items():
        if rule == Rule.KEEP or column not in original.columns:
            continue
        present = original[column].notna()
        n = int(present.sum())
        changed = int(
            (
                original.loc[present, column].astype(str)
                != protected.loc[present, column].astype(str)
            ).sum()
        )
        per_column[column] = changed / n if n else 1.0
        total += n
        masked += changed
    return {
        "sensitive_values": total,
        "masked_values": masked,
        "masking_rate": masked / total if total else 1.0,
        "per_column": per_column,
    }
