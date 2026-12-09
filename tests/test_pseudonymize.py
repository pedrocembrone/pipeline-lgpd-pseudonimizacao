import hashlib
from pathlib import Path

import pytest

from lgpd_pipeline.pseudonymize import (
    KEY_ENV_VAR,
    MissingKeyError,
    load_key,
    pseudonymize,
)

KEY = b"k" * 32
OTHER_KEY = b"x" * 32


def test_same_value_same_token():
    assert pseudonymize("12345678909", KEY, "cpf") == pseudonymize("12345678909", KEY, "cpf")


def test_different_values_different_tokens():
    assert pseudonymize("12345678909", KEY, "cpf") != pseudonymize("98765432100", KEY, "cpf")


def test_different_keys_different_tokens():
    assert pseudonymize("12345678909", KEY, "cpf") != pseudonymize("12345678909", OTHER_KEY, "cpf")


def test_column_is_part_of_the_token():
    assert pseudonymize("same", KEY, "cpf") != pseudonymize("same", KEY, "email")


def test_token_is_not_a_plain_hash():
    plain = hashlib.sha256(b"12345678909").hexdigest()
    assert pseudonymize("12345678909", KEY, "cpf") != plain


def test_token_does_not_contain_the_value():
    token = pseudonymize("12345678909", KEY, "cpf")
    assert "12345678909" not in token
    assert len(token) == 64


def test_missing_value_stays_missing():
    assert pseudonymize(None, KEY, "cpf") is None
    assert pseudonymize(float("nan"), KEY, "cpf") is None


def test_missing_key_fails_closed(monkeypatch):
    monkeypatch.delenv(KEY_ENV_VAR, raising=False)
    with pytest.raises(MissingKeyError):
        load_key()


def test_short_key_fails_closed(monkeypatch):
    monkeypatch.setenv(KEY_ENV_VAR, "too-short")
    with pytest.raises(MissingKeyError):
        load_key()


def test_key_is_read_from_environment(monkeypatch):
    monkeypatch.setenv(KEY_ENV_VAR, "a" * 40)
    assert load_key() == b"a" * 40


def test_no_key_is_hardcoded_in_source():
    src = Path(__file__).resolve().parents[1] / "src"
    for path in src.rglob("*.py"):
        assert f"{KEY_ENV_VAR}=" not in path.read_text(encoding="utf-8"), path
