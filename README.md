# pipeline-lgpd-pseudonimizacao

Python/SQL pipeline that pseudonymizes synthetic personal data with HMAC (key kept outside the code) and reports data quality: completeness, uniqueness and masking rate. LGPD-focused.

This project shows how to apply pseudonymization to personal data in line with Brazil's LGPD, measuring data quality before and after. All data is synthetic, generated with Faker (pt_BR). No real personal data is used.

> Status: work in progress.

## Terminology
- **Pseudonymization** (not anonymization): the data can be linked back to a person by whoever holds the secret key.

## Planned structure
```
src/        pipeline code
tests/      pytest tests
data/       generated data (git-ignored)
output/     reports (git-ignored)
```

## How to run
_To be filled in by upcoming commits._

## Architecture
_To be filled in by upcoming commits._

## Tests
_To be filled in by upcoming commits._
