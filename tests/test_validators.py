import pytest

from lgpd_pipeline.errors import _break_cpf, _format_rg
from lgpd_pipeline.generator import generate_customers
from lgpd_pipeline.validators import is_valid_cpf, is_valid_email, is_valid_rg


@pytest.mark.parametrize("cpf", ["529.982.247-25", "52998224725"])
def test_valid_cpf(cpf):
    assert is_valid_cpf(cpf)


@pytest.mark.parametrize(
    "cpf", ["529.982.247-26", "111.111.111-11", "123", "", None, "abcdefghijk"]
)
def test_invalid_cpf(cpf):
    assert not is_valid_cpf(cpf)


def test_generated_cpfs_are_valid_and_broken_ones_are_not():
    for cpf in generate_customers(100)["cpf"]:
        assert is_valid_cpf(cpf)
        assert not is_valid_cpf(_break_cpf(cpf))


@pytest.mark.parametrize("email", ["ana@example.com", "Ana.Souza+x@mail.com.br"])
def test_valid_email(email):
    assert is_valid_email(email)


@pytest.mark.parametrize("email", ["ana@", "ana.example.com", "ana@example", "", None])
def test_invalid_email(email):
    assert not is_valid_email(email)


@pytest.mark.parametrize("rg", ["123456789", "12345678X", "1234567"])
def test_valid_rg(rg):
    assert is_valid_rg(rg)


@pytest.mark.parametrize(
    "rg", ["12.345.678-9", "12345678-9", "12.345.678", "1234 5678", "X12345678", "123", "", None]
)
def test_rg_with_punctuation_or_bad_format_is_invalid(rg):
    assert not is_valid_rg(rg)


def test_generated_rgs_are_valid_and_formatted_ones_are_not():
    for rg in generate_customers(100)["rg"]:
        assert is_valid_rg(rg)
        assert not is_valid_rg(_format_rg(rg))
