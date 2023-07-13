DROP TABLE IF EXISTS population;
DROP TABLE IF EXISTS disability_by_age;
DROP TABLE IF EXISTS disability_by_type;

CREATE TABLE population (
    district   TEXT PRIMARY KEY,
    population INTEGER NOT NULL
);

CREATE TABLE disability_by_age (
    district  TEXT NOT NULL REFERENCES population (district),
    age_group TEXT NOT NULL,
    people    INTEGER NOT NULL
);

CREATE TABLE disability_by_type (
    district TEXT NOT NULL REFERENCES population (district),
    sex      TEXT NOT NULL,
    type     TEXT NOT NULL,
    people   INTEGER NOT NULL
);
