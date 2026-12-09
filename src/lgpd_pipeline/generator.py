"""Synthetic customer data generator (Faker, pt_BR). No real data is used."""

import pandas as pd
from faker import Faker

COLUMNS = ["customer_id", "name", "cpf", "rg", "email", "phone", "birth_date", "city"]


def generate_customers(n: int, seed: int = 42) -> pd.DataFrame:
    """Return a DataFrame with `n` clean synthetic customers.

    CPF, RG and e-mail are unique and the CPF check digits are valid.
    RG is generated as digits only (the last character may be an X).
    """
    fake = Faker("pt_BR")
    Faker.seed(seed)
    rows = []
    for customer_id in range(1, n + 1):
        rows.append(
            {
                "customer_id": customer_id,
                "name": fake.name(),
                "cpf": fake.unique.cpf(),
                "rg": fake.unique.rg(),
                "email": fake.unique.email(),
                "phone": fake.phone_number(),
                "birth_date": fake.date_of_birth(minimum_age=18, maximum_age=90).isoformat(),
                "city": fake.city(),
            }
        )
    return pd.DataFrame(rows, columns=COLUMNS)
