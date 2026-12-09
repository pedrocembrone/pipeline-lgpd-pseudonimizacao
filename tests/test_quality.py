import pandas as pd

from lgpd_pipeline.quality import completeness, uniqueness, validity
from lgpd_pipeline.validators import is_valid_cpf


def test_completeness_per_column():
    df = pd.DataFrame({"a": [1, None, 3, 4], "b": [None, None, None, "x"]})
    assert completeness(df) == {"a": 0.75, "b": 0.25}


def test_completeness_of_empty_frame():
    assert completeness(pd.DataFrame({"a": []})) == {"a": 0.0}


def test_uniqueness_counts_repeated_rows():
    df = pd.DataFrame({"cpf": ["1", "2", "1", "1", None]})
    result = uniqueness(df, "cpf")
    assert result["non_null"] == 4
    assert result["distinct"] == 2
    assert result["duplicates"] == 2
    assert result["unique_ratio"] == 0.5


def test_validity_ignores_missing_values():
    df = pd.DataFrame({"cpf": ["52998224725", "52998224726", None]})
    result = validity(df, "cpf", is_valid_cpf)
    assert result["non_null"] == 2
    assert result["valid"] == 1
    assert result["valid_ratio"] == 0.5
