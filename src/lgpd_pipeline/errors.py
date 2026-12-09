"""Inject realistic data quality problems into clean synthetic data."""

import numpy as np
import pandas as pd

NULLABLE_COLUMNS = ["email", "phone", "city"]


def _break_cpf(cpf: str) -> str:
    """Change the last check digit so the CPF becomes invalid."""
    last = int(cpf[-1])
    return cpf[:-1] + str((last + 1) % 10)


def _format_rg(rg: str) -> str:
    """Type the RG with dots and hyphen, which the business rule forbids:
    '123456789' -> '12.345.678-9'."""
    return f"{rg[:2]}.{rg[2:5]}.{rg[5:8]}-{rg[8:]}"


def inject_errors(
    df: pd.DataFrame,
    seed: int = 0,
    null_rate: float = 0.05,
    duplicate_rate: float = 0.03,
    invalid_cpf_rate: float = 0.03,
    formatted_rg_rate: float = 0.03,
) -> pd.DataFrame:
    """Return a copy of `df` with nulls, duplicated people, invalid CPFs and
    RGs typed with dots and hyphen.

    Duplicates reuse a person's data under a new customer_id, as happens when the
    same person is registered twice.
    """
    rng = np.random.default_rng(seed)
    out = df.copy().astype(object)

    for column in NULLABLE_COLUMNS:
        mask = rng.random(len(out)) < null_rate
        out.loc[mask, column] = None

    invalid = rng.random(len(out)) < invalid_cpf_rate
    out.loc[invalid, "cpf"] = out.loc[invalid, "cpf"].map(_break_cpf)

    formatted = rng.random(len(out)) < formatted_rg_rate
    out.loc[formatted, "rg"] = out.loc[formatted, "rg"].map(_format_rg)

    n_dupes = int(round(len(out) * duplicate_rate))
    if n_dupes:
        picked = rng.choice(len(out), size=n_dupes, replace=False)
        dupes = out.iloc[picked].copy()
        next_id = int(out["customer_id"].max()) + 1
        dupes["customer_id"] = range(next_id, next_id + n_dupes)
        out = pd.concat([out, dupes], ignore_index=True)

    return out
