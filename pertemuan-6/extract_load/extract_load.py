#!/usr/bin/env python3
"""Extract tables from PostgreSQL (OLTP) and Load them into ClickHouse (OLAP).

Run every table:      python extract_load/extract_load.py
Run one table:        python extract_load/extract_load.py requests

Each run empties the raw table first and loads it again (full refresh), so
running it twice never creates duplicate rows.
"""
import os
import sys
from pathlib import Path

import clickhouse_connect
import pandas as pd
import psycopg2
from dotenv import load_dotenv

HERE = Path(__file__).resolve().parent
load_dotenv(HERE.parent / ".env")

SOURCE_SCHEMA = "supply_app"   # schema in PostgreSQL
TARGET_DATABASE = "raw"        # database in ClickHouse

# One entry per table. To add a table: add its name here and put its
# ClickHouse DDL in extract_load/schema/<table>.sql.
TABLES = ["facilities", "products", "inventory", "requests"]


def connect_postgres():
    return psycopg2.connect(
        host=os.getenv("PG_HOST", "localhost"),
        port=int(os.getenv("PG_PORT", "5433")),
        dbname=os.getenv("PG_DB", "supply_db"),
        user=os.getenv("PG_USER", "postgresdev"),
        password=os.getenv("PG_PASSWORD", "adminpass123"),
    )


def connect_clickhouse():
    return clickhouse_connect.get_client(
        host=os.getenv("CH_HOST", "localhost"),
        port=int(os.getenv("CH_PORT", "8123")),
        username=os.getenv("CH_USER", "clickhousedev"),
        password=os.getenv("CH_PASSWORD", "adminpass123"),
    )


def extract(table: str) -> pd.DataFrame:
    """E: read the whole source table into a DataFrame."""
    connection = connect_postgres()
    try:
        with connection.cursor() as cursor:
            cursor.execute(f"SELECT * FROM {SOURCE_SCHEMA}.{table}")
            columns = [column[0] for column in cursor.description]
            return pd.DataFrame(cursor.fetchall(), columns=columns)
    finally:
        connection.close()


def load(table: str, df: pd.DataFrame) -> int:
    """L: create the raw table if needed, empty it, then insert the DataFrame."""
    client = connect_clickhouse()
    client.command(f"CREATE DATABASE IF NOT EXISTS {TARGET_DATABASE}")
    client.command((HERE / "schema" / f"{table}.sql").read_text())
    client.command(f"TRUNCATE TABLE {TARGET_DATABASE}.{table}")
    if not df.empty:
        # NaN/NaT become None so Nullable columns receive NULL.
        df = df.astype(object).where(df.notna(), None)
        client.insert_df(f"{TARGET_DATABASE}.{table}", df)
    return client.command(f"SELECT count() FROM {TARGET_DATABASE}.{table}")


def run(table: str) -> int:
    df = extract(table)
    print(f"[extract] {SOURCE_SCHEMA}.{table}: {len(df)} rows")
    loaded = load(table, df)
    print(f"[load]    {TARGET_DATABASE}.{table}: {loaded} rows")
    return loaded


if __name__ == "__main__":
    for name in sys.argv[1:] or TABLES:
        run(name)
