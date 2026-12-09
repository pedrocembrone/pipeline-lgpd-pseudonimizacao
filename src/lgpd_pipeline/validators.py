"""Format validators for Brazilian personal data fields."""

import re

from lgpd_pipeline.ingest import is_missing

RG_PATTERN = re.compile(r"^[0-9]{4,13}[0-9X]$")
EMAIL_PATTERN = re.compile(r"^[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}$")


def is_valid_cpf(value: object) -> bool:
    """Check the 11 digits and both CPF check digits.

    Sequences of one repeated digit (e.g. 111.111.111-11) pass the arithmetic
    but are not valid CPFs, so they are rejected.
    """
    if is_missing(value):
        return False
    digits = re.sub(r"\D", "", str(value))
    if len(digits) != 11 or digits == digits[0] * 11:
        return False
    for position in (9, 10):
        total = sum(int(digits[i]) * (position + 1 - i) for i in range(position))
        check = (total * 10) % 11 % 10
        if check != int(digits[position]):
            return False
    return True


def is_valid_rg(value: object) -> bool:
    """Business rule: the RG must be typed without dots, hyphens or spaces.

    Accepts only digits, with an optional final X (used as a check digit by
    some states), 5 to 14 characters long. RG formats and check-digit rules
    differ between states, so this checks the typing rule, not the check digit.
    """
    if is_missing(value):
        return False
    return bool(RG_PATTERN.match(str(value)))


def is_valid_email(value: object) -> bool:
    if is_missing(value):
        return False
    return bool(EMAIL_PATTERN.match(str(value).lower()))
