import sqlite3

from lgpd_pipeline.errors import inject_errors
from lgpd_pipeline.generator import generate_customers
from lgpd_pipeline.model import load_queries, run_query
from lgpd_pipeline.pipeline import run

KEY = b"k" * 32


def _db(tmp_path):
    raw = inject_errors(generate_customers(200))
    csv = tmp_path / "raw.csv"
    raw.to_csv(csv, index=False)
    db = tmp_path / "p.db"
    run(csv, db, tmp_path / "out", KEY)
    return raw, db


def test_fact_has_one_row_per_record(tmp_path):
    raw, db = _db(tmp_path)
    with sqlite3.connect(db) as conn:
        assert conn.execute("SELECT COUNT(*) FROM fact_registration").fetchone()[0] == len(raw)


def test_duplicated_people_query_matches_raw_duplicates(tmp_path):
    raw, db = _db(tmp_path)
    rows = run_query(db, "duplicated_people")
    extra = sum(count - 1 for _, count in rows)
    assert extra == raw["cpf"].duplicated().sum()


def test_no_raw_cpf_in_model(tmp_path):
    raw, db = _db(tmp_path)
    with sqlite3.connect(db) as conn:
        tokens = {r[0] for r in conn.execute("SELECT cpf_token FROM dim_person")}
    digits = set(raw["cpf"].str.replace(r"\D", "", regex=True))
    assert tokens.isdisjoint(digits)


def test_all_example_queries_run(tmp_path):
    _, db = _db(tmp_path)
    for name in load_queries():
        run_query(db, name)
