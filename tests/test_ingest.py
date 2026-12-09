import pandas as pd

from lgpd_pipeline.ingest import RAW_TABLE, load_csv, read_table, standardize, write_table


def _raw():
    return pd.DataFrame(
        {
            "customer_id": ["1", "2"],
            "name": ["  Ana   Souza ", None],
            "cpf": ["123.456.789-09", " 98765432100 "],
            "rg": [" 12345678x ", "12.345.678-9"],
            "email": ["Ana@Example.COM ", None],
            "phone": ["+55 (11) 91234-5678", ""],
            "birth_date": ["1990-05-01", "not a date"],
            "city": ["São Paulo", "  "],
        }
    )


def test_standardize_formats():
    out = standardize(_raw())
    assert out.loc[0, "name"] == "Ana Souza"
    assert out.loc[0, "cpf"] == "12345678909"
    assert out.loc[1, "cpf"] == "98765432100"
    assert out.loc[0, "email"] == "ana@example.com"
    assert out.loc[0, "phone"] == "5511912345678"
    assert out.loc[0, "birth_date"] == "1990-05-01"
    assert out.loc[0, "rg"] == "12345678X"


def test_rg_punctuation_is_kept_so_it_can_be_reported():
    out = standardize(_raw())
    assert out.loc[1, "rg"] == "12.345.678-9"


def test_blank_and_invalid_values_become_null():
    out = standardize(_raw())
    assert pd.isna(out.loc[1, "name"])
    assert pd.isna(out.loc[1, "phone"])
    assert pd.isna(out.loc[1, "city"])
    assert pd.isna(out.loc[1, "birth_date"])


def test_csv_to_sqlite_roundtrip(tmp_path):
    csv = tmp_path / "raw.csv"
    _raw().to_csv(csv, index=False)
    df = standardize(load_csv(csv))
    db = tmp_path / "pipeline.db"
    write_table(df, db, RAW_TABLE)
    back = read_table(db, RAW_TABLE)
    assert len(back) == 2
    assert back.loc[0, "cpf"] == "12345678909"
