"""Load the demographic tables into SQLite and run the queries in sql/."""

import re
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TABLES = ["population", "disability_by_age", "disability_by_type"]


def connect(path=":memory:"):
    """Create the schema and fill it from data/*.csv."""
    connection = sqlite3.connect(path)
    connection.executescript((ROOT / "sql" / "schema.sql").read_text())
    for table in TABLES:
        frame = pd.read_csv(ROOT / "data" / f"{table}.csv")
        frame.to_sql(table, connection, if_exists="append", index=False)
    return connection


def queries():
    """Read sql/queries.sql into {name: statement}, split at the '-- name:' lines."""
    text = (ROOT / "sql" / "queries.sql").read_text()
    blocks = re.split(r"^-- name: *(\w+)\s*$", text, flags=re.M)[1:]
    return dict(zip(blocks[::2], blocks[1::2]))


def run(name, connection=None):
    return pd.read_sql_query(queries()[name], connection or connect())
