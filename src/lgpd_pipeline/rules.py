"""Per-column privacy rules applied after ingestion.

Every column must have an explicit rule. An unknown column raises an error
instead of passing through untouched (fail closed).
"""

from enum import StrEnum

import pandas as pd

from lgpd_pipeline.ingest import is_missing
from lgpd_pipeline.pseudonymize import pseudonymize


class Rule(StrEnum):
    PSEUDONYMIZE = "pseudonymize"  # keyed token, keeps joins and duplicate detection
    MASK = "mask"  # partial display, not reversible
    GENERALIZE = "generalize"  # lower precision (birth date -> year)
    KEEP = "keep"  # not personal data on its own


RULES: dict[str, Rule] = {
    "customer_id": Rule.KEEP,
    "name": Rule.MASK,
    "cpf": Rule.PSEUDONYMIZE,
    "rg": Rule.PSEUDONYMIZE,
    "email": Rule.PSEUDONYMIZE,
    "phone": Rule.MASK,
    "birth_date": Rule.GENERALIZE,
    "city": Rule.KEEP,
}


class UnknownColumnError(ValueError):
    """Raised when a column has no privacy rule."""


def mask_name(value: object) -> str | None:
    """'Ana Souza' -> 'A** S****'"""
    if is_missing(value):
        return None
    return " ".join(part[0] + "*" * (len(part) - 1) for part in str(value).split())


def mask_phone(value: object) -> str | None:
    """Keep only the last two digits: '11912345678' -> '*********78'"""
    if is_missing(value):
        return None
    digits = str(value)
    return "*" * max(len(digits) - 2, 0) + digits[-2:]


def generalize_birth_date(value: object) -> str | None:
    """'1990-05-01' -> '1990'"""
    if is_missing(value):
        return None
    return str(value)[:4]


MASKERS = {"name": mask_name, "phone": mask_phone}
GENERALIZERS = {"birth_date": generalize_birth_date}


def apply_rules(df: pd.DataFrame, key: bytes, rules: dict[str, Rule] = RULES) -> pd.DataFrame:
    """Return a new DataFrame with every column transformed by its rule."""
    unknown = [c for c in df.columns if c not in rules]
    if unknown:
        raise UnknownColumnError(f"No privacy rule for columns: {unknown}")

    out = pd.DataFrame(index=df.index)
    for column in df.columns:
        rule = rules[column]
        if rule == Rule.KEEP:
            out[column] = df[column]
        elif rule == Rule.PSEUDONYMIZE:
            out[column] = df[column].map(lambda v, c=column: pseudonymize(v, key, c))
        elif rule == Rule.MASK:
            out[column] = df[column].map(MASKERS[column])
        elif rule == Rule.GENERALIZE:
            out[column] = df[column].map(GENERALIZERS[column])
        else:
            raise ValueError(f"Unknown rule {rule!r} for column {column!r}")
    return out
