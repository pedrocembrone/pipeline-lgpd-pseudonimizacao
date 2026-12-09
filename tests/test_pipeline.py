import sqlite3

from lgpd_pipeline.errors import inject_errors
from lgpd_pipeline.generator import generate_customers
from lgpd_pipeline.pipeline import PROTECTED_TABLE, run
from lgpd_pipeline.quality import masking_rate
from lgpd_pipeline.rules import RULES

KEY = b"k" * 32


def _run(tmp_path, rows=200):
    csv = tmp_path / "raw.csv"
    inject_errors(generate_customers(rows)).to_csv(csv, index=False)
    report = run(csv, tmp_path / "p.db", tmp_path / "out", KEY)
    return report, tmp_path


def test_masking_rate_is_total(tmp_path):
    report, _ = _run(tmp_path)
    assert report["masking"]["masking_rate"] == 1.0


def test_report_finds_injected_problems(tmp_path):
    report, _ = _run(tmp_path)
    cpf = next(u for u in report["uniqueness"] if u["column"] == "cpf")
    assert cpf["duplicates"] > 0
    assert report["uniqueness_after"]["duplicates"] == cpf["duplicates"]
    cpf_validity = next(v for v in report["validity"] if v["column"] == "cpf")
    assert cpf_validity["invalid"] > 0
    assert report["completeness"]["email"] < 1.0
    rg_validity = next(v for v in report["validity"] if v["column"] == "rg")
    assert rg_validity["invalid"] > 0


def test_writes_report_and_protected_table(tmp_path):
    _, path = _run(tmp_path)
    assert "Masking rate" in (path / "out" / "report.md").read_text()
    with sqlite3.connect(path / "p.db") as conn:
        cols = [r[1] for r in conn.execute(f"PRAGMA table_info({PROTECTED_TABLE})")]
    assert "cpf" in cols


def test_masking_rate_detects_a_leak():
    import pandas as pd

    original = pd.DataFrame({"cpf": ["1", "2"], "city": ["a", "b"]})
    leaked = pd.DataFrame({"cpf": ["token", "2"], "city": ["a", "b"]})
    result = masking_rate(original, leaked, {"cpf": RULES["cpf"], "city": "keep"})
    assert result["masking_rate"] == 0.5
