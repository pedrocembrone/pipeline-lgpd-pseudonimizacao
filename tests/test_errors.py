from lgpd_pipeline.errors import inject_errors
from lgpd_pipeline.generator import generate_customers


def test_does_not_modify_input():
    clean = generate_customers(100)
    before = clean.copy()
    inject_errors(clean)
    assert clean.equals(before)


def test_adds_duplicated_people_with_new_ids():
    clean = generate_customers(100)
    dirty = inject_errors(clean, duplicate_rate=0.05, null_rate=0, invalid_cpf_rate=0)
    assert len(dirty) == 105
    assert dirty["customer_id"].is_unique
    assert dirty["cpf"].duplicated().sum() == 5


def test_adds_nulls():
    dirty = inject_errors(generate_customers(500), null_rate=0.1)
    assert dirty["email"].isna().sum() > 0


def test_types_some_rgs_with_dots_and_hyphen():
    clean = generate_customers(500)
    dirty = inject_errors(clean, formatted_rg_rate=0.1, duplicate_rate=0, null_rate=0)
    formatted = dirty["rg"].str.contains(r"[.-]", regex=True)
    assert formatted.sum() > 0
    assert not clean["rg"].str.contains(r"[.-]", regex=True).any()


def test_breaks_some_cpfs():
    clean = generate_customers(500)
    dirty = inject_errors(clean, invalid_cpf_rate=0.1, duplicate_rate=0, null_rate=0)
    changed = (dirty["cpf"] != clean["cpf"]).sum()
    assert changed > 0
