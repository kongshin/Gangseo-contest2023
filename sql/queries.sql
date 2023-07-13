-- name: by_age
SELECT age_group, SUM(people) AS people
FROM disability_by_age
GROUP BY age_group
ORDER BY age_group;

-- name: by_type
SELECT type, SUM(people) AS people
FROM disability_by_type
GROUP BY type
ORDER BY people DESC;

-- name: ratio_by_district
SELECT d.district,
       d.people,
       p.population,
       ROUND(1.0 * d.people / p.population, 3) AS ratio
FROM (
    SELECT district, SUM(people) AS people
    FROM disability_by_type
    GROUP BY district
) AS d
JOIN population AS p ON p.district = d.district
ORDER BY ratio DESC, d.district;
