import pytest

from lgpd_pipeline.errors import _break_cpf
from lgpd_pipeline.generator import generate_customers
from lgpd_pipeline.validators import is_valid_cpf, is_valid_email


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
