"""End-to-end pipeline.

python -m lgpd_pipeline.pipeline --input data/customers_raw.csv
"""

import argparse
import logging
from pathlib import Path

from dotenv import load_dotenv

from lgpd_pipeline.ingest import RAW_TABLE, load_csv, standardize, write_table
from lgpd_pipeline.model import build_star_schema
from lgpd_pipeline.pseudonymize import load_key
from lgpd_pipeline.report import build_report, render_markdown
from lgpd_pipeline.rules import apply_rules

PROTECTED_TABLE = "pseudonymized_customers"

logger = logging.getLogger(__name__)


def run(input_csv: Path, db_path: Path, output_dir: Path, key: bytes) -> dict:
    standardized = standardize(load_csv(input_csv))
    logger.info("Loaded and standardized %d rows from %s", len(standardized), input_csv)
    write_table(standardized, db_path, RAW_TABLE)

    protected = apply_rules(standardized, key)
    write_table(protected, db_path, PROTECTED_TABLE)
    logger.info("Applied privacy rules to %d columns", len(protected.columns))

    build_star_schema(db_path)
    logger.info("Built star schema in %s", db_path)

    report = build_report(standardized, protected)
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "report.md").write_text(render_markdown(report), encoding="utf-8")
    logger.info("Wrote report to %s", output_dir / "report.md")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the LGPD pseudonymization pipeline.")
    parser.add_argument("--input", type=Path, default=Path("data/customers_raw.csv"))
    parser.add_argument("--db", type=Path, default=Path("data/pipeline.db"))
    parser.add_argument("--output", type=Path, default=Path("output"))
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s"
    )
    load_dotenv()
    report = run(args.input, args.db, args.output, load_key())
    logger.info(
        "Processed %d rows. Masking rate: %.1f%%",
        report["rows"],
        report["masking"]["masking_rate"] * 100,
    )


if __name__ == "__main__":
    main()
