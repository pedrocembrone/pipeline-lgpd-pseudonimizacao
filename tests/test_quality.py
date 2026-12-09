import pandas as pd

from lgpd_pipeline.quality import completeness


def test_completeness_per_column():
    df = pd.DataFrame({"a": [1, None, 3, 4], "b": [None, None, None, "x"]})
    assert completeness(df) == {"a": 0.75, "b": 0.25}


def test_completeness_of_empty_frame():
    assert completeness(pd.DataFrame({"a": []})) == {"a": 0.0}


def test_uniqueness_counts_repeated_rows():
    from lgpd_pipeline.quality import uniqueness

    df = pd.DataFrame({"cpf": ["1", "2", "1", "1", None]})
    result = uniqueness(df, "cpf")
    assert result["non_null"] == 4
    assert result["distinct"] == 2
    assert result["duplicates"] == 2
    assert result["unique_ratio"] == 0.5
