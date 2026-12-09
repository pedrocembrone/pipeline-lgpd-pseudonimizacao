import sys

from lgpd_pipeline import generate


def test_generate_cli_writes_csv(tmp_path, monkeypatch):
    out = tmp_path / "raw.csv"
    monkeypatch.setattr(sys, "argv", ["generate", "--rows", "10", "--out", str(out)])
    generate.main()
    assert out.exists()
