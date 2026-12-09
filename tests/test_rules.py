import pandas as pd
import pytest

from lgpd_pipeline.rules import (
    UnknownColumnError,
    apply_rules,
    generalize_birth_date,
    mask_name,
    mask_phone,
)

KEY = b"k" * 32


def _df():
    return pd.DataFrame(
        {
            "customer_id": [1, 2, 3],
            "name": ["Ana Souza", "Bruno Lima", None],
            "cpf": ["12345678909", "98765432100", "12345678909"],
            "rg": ["123456789", "98765432X", "123456789"],
            "email": ["ana@example.com", None, "ana@example.com"],
            "phone": ["11912345678", "21998765432", None],
            "birth_date": ["1990-05-01", "1985-12-31", None],
            "city": ["São Paulo", "Rio de Janeiro", "Recife"],
        }
    )


def test_maskers():
    assert mask_name("Ana Souza") == "A** S****"
    assert mask_phone("11912345678") == "*********78"
    assert generalize_birth_date("1990-05-01") == "1990"


def test_no_original_sensitive_value_survives():
    raw = _df()
    out = apply_rules(raw, KEY)
    for column in ["name", "cpf", "rg", "email", "phone", "birth_date"]:
        originals = set(raw[column].dropna())
        assert originals.isdisjoint(set(out[column].dropna())), column


def test_kept_columns_are_unchanged():
    raw = _df()
    out = apply_rules(raw, KEY)
    assert out["customer_id"].tolist() == raw["customer_id"].tolist()
    assert out["city"].tolist() == raw["city"].tolist()


def test_duplicates_remain_detectable_after_pseudonymization():
    out = apply_rules(_df(), KEY)
    assert out.loc[0, "cpf"] == out.loc[2, "cpf"]
    assert out.loc[0, "cpf"] != out.loc[1, "cpf"]


def test_missing_values_stay_missing():
    out = apply_rules(_df(), KEY)
    assert pd.isna(out.loc[2, "name"])
    assert pd.isna(out.loc[1, "email"])
    assert pd.isna(out.loc[2, "phone"])


def test_unknown_column_fails_closed():
    df = _df().assign(passport="AB123456")
    with pytest.raises(UnknownColumnError):
        apply_rules(df, KEY)
