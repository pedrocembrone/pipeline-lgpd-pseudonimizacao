# Architecture

```mermaid
flowchart LR
    A[Faker pt_BR generator] -->|inject errors| B[(customers_raw.csv)]
    B --> C[Ingest and standardize]
    C --> D[(raw_customers<br/>SQLite)]
    C --> E[Privacy rules<br/>HMAC / mask / generalize]
    K[[PSEUDONYMIZATION_KEY<br/>environment / .env]] -.-> E
    E --> F[(pseudonymized_customers<br/>SQLite)]
    F --> G[Star schema<br/>dim_person, dim_city,<br/>dim_birth_year, fact_registration]
    C --> H[Quality checks<br/>completeness, uniqueness, validity]
    E --> I[Masking rate]
    H --> J[output/report.md]
    I --> J
```

## Layers

| Layer | Where | Contains personal data? |
|---|---|---|
| Source | `data/customers_raw.csv` | Yes (synthetic) |
| Raw | `raw_customers` table | Yes (synthetic, standardized) |
| Pseudonymized | `pseudonymized_customers` table | Tokens and masked values only |
| Analytical | star schema tables | Tokens and generalized values only |
| Report | `output/report.md` | Aggregates only |

## Privacy rules

| Column | Rule | Why |
|---|---|---|
| customer_id | keep | Internal surrogate key |
| name | mask | Readable for support, not identifying on its own |
| cpf | pseudonymize | Needed for joins and duplicate detection |
| rg | pseudonymize | Second identifier; also validated for the digits-only typing rule |
| email | pseudonymize | Needed for joins and duplicate detection |
| phone | mask | Last two digits help support confirm a contact |
| birth_date | generalize | Year is enough for age analysis |
| city | keep | Low granularity |

A column without a rule makes the pipeline stop (fail closed), so a new
personal-data column can never pass through by accident.

## Design decisions

- **HMAC-SHA256 instead of a plain hash.** CPFs have a small, known format,
  so an unkeyed SHA-256 of every possible CPF can be precomputed and reversed.
  With HMAC, recomputing a token needs the secret key.
- **Column name inside the HMAC message.** The same value in two columns
  produces different tokens, so tokens cannot be cross-matched between fields.
- **Deterministic tokens.** The same CPF always gives the same token under the
  same key, which keeps joins and duplicate detection working.
- **Quality checks run on the standardized data, before protection.** Validity
  of a CPF cannot be checked after it becomes a token.
- **RG punctuation is reported, not silently removed.** The business rule
  says the RG is typed as digits only, so a formatted RG is a data entry
  problem the report must show. It is still pseudonymized, so it never
  leaks, but its token differs from the digits-only form until the source
  is fixed.

# Threat model

Scope: this pipeline and the files it produces. All data is synthetic.

| Threat | Mitigation in this project | Residual risk / next step |
|---|---|---|
| Secret key committed to Git | Key only read from the environment; `.env` is git-ignored; a test fails if the key is hardcoded in `src/` | Use a secrets manager (e.g. a cloud KMS or Vault) in production |
| Dictionary attack on tokens | HMAC with a key of at least 32 characters; the pipeline refuses shorter keys | Anyone with the key can re-link: restrict and log key access |
| Key leaked | Rotating the key changes every token | Rotation breaks joins with old tokens; plan re-tokenization |
| Raw layer exposed | Raw data is kept local and git-ignored | Encrypt the raw layer at rest and limit who can read it |
| New PII column added to the source | Unknown columns stop the pipeline | Review rules whenever the source schema changes |
| Re-identification by combining fields | Birth date generalized to year, name and phone masked | City + birth year can still narrow down people in small towns: consider k-anonymity checks |
| Personal data in the report | Report shows only counts and percentages | None known |

Pseudonymized data is still personal data under the LGPD (Art. 13, §4,
defines pseudonymization), because the key holder can re-link it.
