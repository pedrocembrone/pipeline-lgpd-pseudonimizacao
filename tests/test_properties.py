from hypothesis import given
from hypothesis import strategies as st

from lgpd_pipeline.errors import _break_cpf, _format_rg
from lgpd_pipeline.pseudonymize import pseudonymize
from lgpd_pipeline.validators import is_valid_cpf, is_valid_rg

KEY = b"k" * 32


def _cpf_from(base: list[int]) -> str:
    digits = base[:]
    for position in (9, 10):
        total = sum(d * (position + 1 - i) for i, d in enumerate(digits))
        digits.append((total * 10) % 11 % 10)
    return "".join(map(str, digits))


cpf_bases = st.lists(st.integers(0, 9), min_size=9, max_size=9).filter(lambda b: len(set(b)) > 1)


@given(cpf_bases)
def test_any_generated_cpf_is_valid_and_breaking_it_makes_it_invalid(base):
    cpf = _cpf_from(base)
    assert is_valid_cpf(cpf)
    assert not is_valid_cpf(_break_cpf(cpf))


@given(st.text(min_size=1))
def test_token_is_always_64_hex_chars(value):
    token = pseudonymize(value, KEY, "cpf")
    assert len(token) == 64
    int(token, 16)


@given(st.text(alphabet="0123456789", min_size=9, max_size=9))
def test_any_digits_only_rg_is_valid_and_formatting_it_makes_it_invalid(rg):
    assert is_valid_rg(rg)
    assert not is_valid_rg(_format_rg(rg))
