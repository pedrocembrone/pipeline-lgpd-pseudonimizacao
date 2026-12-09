"""CLI: python -m lgpd_pipeline.generate --rows 1000 --out data/customers_raw.csv"""

import argparse
from pathlib import Path

from lgpd_pipeline.errors import inject_errors
from lgpd_pipeline.generator import generate_customers


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic customer data.")
    parser.add_argument("--rows", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--clean", action="store_true", help="Skip error injection.")
    parser.add_argument("--out", type=Path, default=Path("data/customers_raw.csv"))
    args = parser.parse_args()

    df = generate_customers(args.rows, seed=args.seed)
    if not args.clean:
        df = inject_errors(df, seed=args.seed)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(args.out, index=False)
    print(f"Wrote {len(df)} synthetic rows to {args.out}")


if __name__ == "__main__":
    main()
