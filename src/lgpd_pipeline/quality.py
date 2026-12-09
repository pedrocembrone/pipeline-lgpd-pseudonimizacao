"""Data quality checks. Every metric is computed from the data it receives."""

import pandas as pd


def completeness(df: pd.DataFrame) -> dict[str, float]:
    """Share of non-missing values per column (0.0 to 1.0)."""
    if len(df) == 0:
        return {column: 0.0 for column in df.columns}
    return {column: float(df[column].notna().mean()) for column in df.columns}
