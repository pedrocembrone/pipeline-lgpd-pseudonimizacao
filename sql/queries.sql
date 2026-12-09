-- Example analytical queries on the star schema.

-- name: duplicated_people
-- People registered more than once, found by CPF token without exposing the CPF.
SELECT p.person_key, COUNT(*) AS registrations
FROM fact_registration AS f
JOIN dim_person AS p USING (person_key)
GROUP BY p.person_key
HAVING COUNT(*) > 1
ORDER BY registrations DESC;

-- name: registrations_by_decade
SELECT b.birth_decade, COUNT(*) AS registrations
FROM fact_registration AS f
JOIN dim_birth_year AS b USING (birth_year_key)
GROUP BY b.birth_decade
ORDER BY b.birth_decade;

-- name: contact_completeness_by_city
SELECT ci.city,
       COUNT(*) AS registrations,
       ROUND(AVG(f.has_email) * 100, 1) AS pct_with_email,
       ROUND(AVG(f.has_phone) * 100, 1) AS pct_with_phone
FROM fact_registration AS f
JOIN dim_city AS ci USING (city_key)
GROUP BY ci.city
ORDER BY registrations DESC
LIMIT 10;
