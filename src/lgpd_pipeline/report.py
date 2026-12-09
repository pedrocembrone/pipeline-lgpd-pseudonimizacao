"""Build and render the data quality report (Markdown)."""

from datetime import UTC, datetime

import pandas as pd

from lgpd_pipeline.quality import completeness, masking_rate, uniqueness, validity
from lgpd_pipeline.rules import RULES
from lgpd_pipeline.validators import is_valid_cpf, is_valid_email, is_valid_rg


def build_report(standardized: pd.DataFrame, protected: pd.DataFrame) -> dict:
    """Quality metrics before protection and privacy metrics after it."""
    return {
        "generated_at": datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC"),
        "rows": len(standardized),
        "completeness": completeness(standardized),
        "uniqueness": [
            uniqueness(standardized, "customer_id"),
            uniqueness(standardized, "cpf"),
            uniqueness(standardized, "rg"),
            uniqueness(standardized, "email"),
        ],
        "uniqueness_after": uniqueness(protected, "cpf"),
        "validity": [
            validity(standardized, "cpf", is_valid_cpf),
            validity(standardized, "rg", is_valid_rg),
            validity(standardized, "email", is_valid_email),
        ],
        "masking": masking_rate(standardized, protected, RULES),
        "rules": RULES,
    }


def _pct(value: float) -> str:
    return f"{value * 100:.1f}%"


def render_markdown(report: dict) -> str:
    lines = [
        "# Data Quality and Pseudonymization Report",
        "",
        f"Generated at {report['generated_at']} from {report['rows']} synthetic records.",
        "",
        "## Completeness",
        "",
        "| Column | Non-missing |",
        "|---|---|",
    ]
    lines += [f"| {c} | {_pct(v)} |" for c, v in report["completeness"].items()]

    lines += [
        "",
        "## Uniqueness",
        "",
        "| Column | Non-missing | Distinct | Duplicate rows |",
        "|---|---|---|---|",
    ]
    for u in report["uniqueness"]:
        lines.append(f"| {u['column']} | {u['non_null']} | {u['distinct']} | {u['duplicates']} |")
    after = report["uniqueness_after"]
    lines += [
        "",
        f"After pseudonymization, the CPF token column has {after['duplicates']} "
        "duplicate rows, so duplicates stay detectable without exposing the CPF.",
    ]

    lines += [
        "",
        "## Validity",
        "",
        "| Column | Non-missing | Valid | Invalid | Valid share |",
        "|---|---|---|---|---|",
    ]
    for v in report["validity"]:
        lines.append(
            f"| {v['column']} | {v['non_null']} | {v['valid']} | {v['invalid']} "
            f"| {_pct(v['valid_ratio'])} |"
        )

    m = report["masking"]
    lines += [
        "",
        "## Masking rate",
        "",
        f"{m['masked_values']} of {m['sensitive_values']} sensitive values were "
        f"transformed: **{_pct(m['masking_rate'])}** (target: 100%).",
        "",
        "| Column | Rule | Masked |",
        "|---|---|---|",
    ]
    for column, rate in m["per_column"].items():
        lines.append(f"| {column} | {report['rules'][column]} | {_pct(rate)} |")
    return "\n".join(lines) + "\n"
