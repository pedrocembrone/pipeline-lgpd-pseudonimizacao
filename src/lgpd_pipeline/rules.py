"""Per-column privacy rules applied after ingestion.

Every column must have an explicit rule. An unknown column raises an error
instead of passing through untouched (fail closed).
"""

import pandas as pd

from lgpd_pipeline.ingest import is_missing
from lgpd_pipeline.pseudonymize import pseudonymize

PSEUDONYMIZE = "pseudonymize"  # keyed token, keeps joins and duplicate detection
MASK = "mask"                  # partial display, not reversible
GENERALIZE = "generalize"      # lower precision (birth date -> year)
KEEP = "keep"                  # not personal data on its own

RULES = {
    "customer_id": KEEP,
    "name": MASK,
    "cpf": PSEUDONYMIZE,
    "rg": PSEUDONYMIZE,
    "email": PSEUDONYMIZE,
    "phone": MASK,
    "birth_date": GENERALIZE,
    "city": KEEP,
}

PROTECTED_RULES = {PSEUDONYMIZE, MASK, GENERALIZE}


class UnknownColumnError(ValueError):
    """Raised when a column has no privacy rule."""


def mask_name(value):
    """'Ana Souza' -> 'A** S****'"""
    if is_missing(value):
        return None
    return " ".join(part[0] + "*" * (len(part) - 1) for part in str(value).split())


def mask_phone(value):
    """Keep only the last two digits: '11912345678' -> '*********78'"""
    if is_missing(value):
        return None
    digits = str(value)
    return "*" * max(len(digits) - 2, 0) + digits[-2:]


def generalize_birth_date(value):
    """'1990-05-01' -> '1990'"""
    if is_missing(value):
        return None
    return str(value)[:4]


MASKERS = {"name": mask_name, "phone": mask_phone}
GENERALIZERS = {"birth_date": generalize_birth_date}


def apply_rules(df: pd.DataFrame, key: bytes, rules: dict = RULES) -> pd.DataFrame:
    """Return a new DataFrame with every column transformed by its rule."""
    unknown = [c for c in df.columns if c not in rules]
    if unknown:
        raise UnknownColumnError(f"No privacy rule for columns: {unknown}")

    out = pd.DataFrame(index=df.index)
    for column in df.columns:
        rule = rules[column]
        if rule == KEEP:
            out[column] = df[column]
        elif rule == PSEUDONYMIZE:
            out[column] = df[column].map(lambda v, c=column: pseudonymize(v, key, c))
        elif rule == MASK:
            out[column] = df[column].map(MASKERS[column])
        elif rule == GENERALIZE:
            out[column] = df[column].map(GENERALIZERS[column])
        else:
            raise ValueError(f"Unknown rule {rule!r} for column {column!r}")
    return out
