# pipeline-lgpd-pseudonimizacao

![CI](https://github.com/pedrocembrone/pipeline-lgpd-pseudonimizacao/actions/workflows/ci.yml/badge.svg)

Python/SQL pipeline that pseudonymizes synthetic personal data with HMAC (key kept outside the code) and reports data quality: completeness, uniqueness and masking rate. LGPD-focused.

All data is synthetic, generated with Faker (pt_BR). No real personal data is used.

## What it does

1. **Generates** synthetic customers (name, CPF, RG, e-mail, phone, birth date, city) and injects realistic problems: missing values, people registered twice, CPFs with a wrong check digit and RGs typed with dots and hyphen.
2. **Ingests** the CSV, standardizes formats and stores a raw layer in SQLite.
3. **Checks quality** on the standardized data: completeness, uniqueness and validity (CPF check digits, RG typed as digits only, e-mail format).
4. **Protects** each column with an explicit rule: CPF, RG and e-mail are pseudonymized with HMAC-SHA256, name and phone are masked, birth date is generalized to the year. A column without a rule stops the pipeline.
5. **Measures the masking rate**: the share of sensitive values that were transformed (target: 100%).
6. **Models** the pseudonymized data as a star schema and writes a Markdown report.

### Pseudonymization, not anonymization

Whoever holds the secret key can recompute tokens and re-link them to people, so the output is **pseudonymized** (LGPD, Art. 13, §4) and is still personal data. The key never lives in the code.

## Tech stack

Python 3.11+, Pandas, SQLite (SQL), Faker, python-dotenv. Tooling: pytest, Hypothesis, pytest-cov, Ruff, mypy and GitHub Actions.

## How to run

```bash
git clone https://github.com/pedrocembrone/pipeline-lgpd-pseudonimizacao.git
cd pipeline-lgpd-pseudonimizacao
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -e ".[dev]"

cp .env.example .env               # Windows: copy .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"   # paste the result into .env

python -m lgpd_pipeline.generate --rows 1000 --seed 42
python -m lgpd_pipeline.pipeline
```

Outputs (git-ignored):
- `data/customers_raw.csv`: synthetic input with injected errors
- `data/pipeline.db`: SQLite with `raw_customers`, `pseudonymized_customers` and the star schema
- `output/report.md`: quality and masking report

## Sample output

From [docs/sample_report.md](docs/sample_report.md), generated with the commands above (seed 42). Values depend on the seed and row count.

| Check | Result |
|---|---|
| Records | 1030 (1000 people + 30 duplicate registrations) |
| CPF duplicates found | 30 rows, also detectable after pseudonymization |
| Invalid CPFs found | 30 |
| RGs typed with dots or hyphen | 31 |
| Masking rate | 100.0% (6088 of 6088 sensitive values) |

Pseudonymized rows look like this:

| customer_id | name | cpf | rg | phone | birth_date | city |
|---|---|---|---|---|---|---|
| 1 | B***** A**** | d0679561…34aa | 25ad014a…f8df | \*\*\*\*\*\*\*\*16 | 1942 | Pereira Paulista |

## Architecture

See [docs/architecture.md](docs/architecture.md) for the data-flow diagram, privacy rules, design decisions and threat model.

```
src/lgpd_pipeline/
  generator.py      synthetic data (Faker pt_BR)
  errors.py         injected quality problems
  ingest.py         CSV -> standardized raw layer (SQLite)
  pseudonymize.py   HMAC-SHA256 with key from the environment
  rules.py          per-column privacy rules (fail closed)
  validators.py     CPF, RG and e-mail validation
  quality.py        completeness, uniqueness, validity, masking rate
  report.py         Markdown report
  model.py          star schema builder
  pipeline.py       end-to-end CLI
sql/
  star_schema.sql   dimensional model
  queries.sql       example analytical queries
tests/              pytest suite
docs/               architecture, threat model, sample report
```

## Tests and quality checks

```bash
python -m pytest --cov=lgpd_pipeline --cov-report=term-missing
python -m ruff check .
python -m ruff format --check .
python -m mypy src
```

All four run on every push in GitHub Actions, on Python 3.11, 3.12 and 3.13.

The suite covers token determinism and key separation, fail-closed key loading, a guard against hardcoded keys, privacy rules (no original sensitive value survives), quality metrics, CPF, RG and e-mail validation, property-based tests with Hypothesis, the CLI, the end-to-end pipeline and the star schema.

## Screenshots

Pipeline run (Windows, VS Code):

![Pipeline run](docs/images/pipeline-run.png)

Test suite:

![Tests](docs/images/tests.png)

Generated report (`output/report.md`, Markdown preview):

![Report preview](docs/images/report-preview.png)

## RG typing rule

The RG must be typed **without dots, hyphens or spaces** (only digits, with an optional final X). Ingestion trims and upper-cases the RG but deliberately does **not** remove punctuation, so an RG typed as `12.345.678-9` reaches the validity check and is reported instead of being silently fixed. RG formats differ between Brazilian states, so the rule checks how it was typed (5 to 14 characters), not the check digit.

## Limitations

- SQLite is used for simplicity; a production version would use a warehouse and a secrets manager.
- City and birth year can still narrow down people in small towns; see the threat model.
