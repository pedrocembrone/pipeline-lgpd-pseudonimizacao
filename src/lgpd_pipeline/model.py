"""Build the star schema in SQLite from the pseudonymized layer."""

import sqlite3
from pathlib import Path

SQL_DIR = Path(__file__).resolve().parents[2] / "sql"


def build_star_schema(db_path: Path) -> None:
    script = (SQL_DIR / "star_schema.sql").read_text(encoding="utf-8")
    with sqlite3.connect(db_path) as conn:
        conn.executescript(script)


def load_queries() -> dict[str, str]:
    """Parse sql/queries.sql into {name: query} using '-- name:' markers."""
    queries: dict[str, str] = {}
    name: str | None = None
    buffer: list[str] = []
    for line in (SQL_DIR / "queries.sql").read_text(encoding="utf-8").splitlines():
        if line.startswith("-- name:"):
            if name:
                queries[name] = "\n".join(buffer).strip()
            name, buffer = line.split(":", 1)[1].strip(), []
        elif name:
            buffer.append(line)
    if name:
        queries[name] = "\n".join(buffer).strip()
    return queries


def run_query(db_path: Path, name: str) -> list[tuple]:
    with sqlite3.connect(db_path) as conn:
        return conn.execute(load_queries()[name]).fetchall()
