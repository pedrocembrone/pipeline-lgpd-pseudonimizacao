from lgpd_pipeline.generator import COLUMNS, generate_customers


def test_shape_and_columns():
    df = generate_customers(50)
    assert list(df.columns) == COLUMNS
    assert len(df) == 50


def test_is_reproducible_with_same_seed():
    a = generate_customers(20, seed=1)
    b = generate_customers(20, seed=1)
    assert a.equals(b)


def test_cpf_and_email_are_unique():
    df = generate_customers(200)
    assert df["cpf"].is_unique
    assert df["email"].is_unique
