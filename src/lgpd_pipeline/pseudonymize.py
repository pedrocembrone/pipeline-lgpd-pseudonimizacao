"""Keyed pseudonymization with HMAC-SHA256.

The secret key never lives in the code: it is read from the
PSEUDONYMIZATION_KEY environment variable (or a local, git-ignored .env file).
Without the key, a token cannot be reversed or recomputed, so a plain
dictionary attack over all possible CPFs does not work as it would against an
unkeyed hash. Whoever holds the key can re-link tokens to people, which is why
this is pseudonymization and not anonymization under the LGPD.
"""

import hashlib
import hmac
import os

from lgpd_pipeline.ingest import is_missing

KEY_ENV_VAR = "PSEUDONYMIZATION_KEY"
MIN_KEY_LENGTH = 32


class MissingKeyError(RuntimeError):
    """Raised when the pseudonymization key is absent or too short."""


def load_key() -> bytes:
    """Read the secret key from the environment. Fail closed if it is unusable."""
    value = os.environ.get(KEY_ENV_VAR, "")
    if len(value) < MIN_KEY_LENGTH:
        raise MissingKeyError(
            f"Set {KEY_ENV_VAR} to a random secret of at least {MIN_KEY_LENGTH} characters."
        )
    return value.encode("utf-8")


def pseudonymize(value: object, key: bytes, column: str) -> str | None:
    """Return a deterministic HMAC-SHA256 token for `value`.

    The column name is part of the message (domain separation), so the same
    value in two different columns produces two different tokens.
    Missing values stay missing.
    """
    if is_missing(value):
        return None
    message = f"{column}|{value}".encode()
    return hmac.new(key, message, hashlib.sha256).hexdigest()
