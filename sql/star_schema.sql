-- Star schema built only from the pseudonymized layer.
-- Grain of the fact table: one row per source registration record.
-- No raw CPF, e-mail, name or phone reaches this model.

DROP TABLE IF EXISTS fact_registration;
DROP TABLE IF EXISTS dim_person;
DROP TABLE IF EXISTS dim_city;
DROP TABLE IF EXISTS dim_birth_year;

CREATE TABLE dim_person (
    person_key   INTEGER PRIMARY KEY,
    cpf_token    TEXT NOT NULL UNIQUE
);

CREATE TABLE dim_city (
    city_key     INTEGER PRIMARY KEY,
    city         TEXT NOT NULL UNIQUE
);

CREATE TABLE dim_birth_year (
    birth_year_key INTEGER PRIMARY KEY,
    birth_year     INTEGER NOT NULL UNIQUE,
    birth_decade   INTEGER NOT NULL
);

CREATE TABLE fact_registration (
    customer_id     INTEGER PRIMARY KEY,
    person_key      INTEGER REFERENCES dim_person(person_key),
    city_key        INTEGER REFERENCES dim_city(city_key),
    birth_year_key  INTEGER REFERENCES dim_birth_year(birth_year_key),
    has_email       INTEGER NOT NULL,
    has_phone       INTEGER NOT NULL
);

INSERT INTO dim_person (cpf_token)
SELECT DISTINCT cpf FROM pseudonymized_customers WHERE cpf IS NOT NULL;

INSERT INTO dim_city (city)
SELECT DISTINCT city FROM pseudonymized_customers WHERE city IS NOT NULL;

INSERT INTO dim_birth_year (birth_year, birth_decade)
SELECT DISTINCT CAST(birth_date AS INTEGER), (CAST(birth_date AS INTEGER) / 10) * 10
FROM pseudonymized_customers WHERE birth_date IS NOT NULL;

INSERT INTO fact_registration
SELECT
    c.customer_id,
    p.person_key,
    ci.city_key,
    b.birth_year_key,
    c.email IS NOT NULL,
    c.phone IS NOT NULL
FROM pseudonymized_customers AS c
LEFT JOIN dim_person     AS p  ON p.cpf_token = c.cpf
LEFT JOIN dim_city       AS ci ON ci.city = c.city
LEFT JOIN dim_birth_year AS b  ON b.birth_year = CAST(c.birth_date AS INTEGER);
