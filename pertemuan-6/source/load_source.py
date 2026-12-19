#!/usr/bin/env python3
"""Fill the source PostgreSQL (OLTP) with the practice data.

Run once before the pipeline:
    python source/load_source.py

The script drops and recreates schema supply_app, so only use it on the
practice database from docker-compose.yml.
"""
import os
from pathlib import Path

import psycopg2
from dotenv import load_dotenv

HERE = Path(__file__).resolve().parent
load_dotenv(HERE.parent / ".env")

# Parents first, so foreign keys always find their target rows.
TABLES = ["facilities", "products", "inventory", "requests", "request_lines"]

connection = psycopg2.connect(
    host=os.getenv("PG_HOST", "localhost"),
    port=int(os.getenv("PG_PORT", "5433")),
    dbname=os.getenv("PG_DB", "supply_db"),
    user=os.getenv("PG_USER", "postgresdev"),
    password=os.getenv("PG_PASSWORD", "adminpass123"),
)

with connection, connection.cursor() as cursor:
    cursor.execute((HERE / "schema.sql").read_text())
    for table in TABLES:
        with open(HERE / "data" / f"{table}.csv", newline="") as csv_file:
            cursor.copy_expert(
                f"COPY supply_app.{table} FROM STDIN WITH (FORMAT csv, HEADER true)",
                csv_file,
            )
        cursor.execute(f"SELECT count(*) FROM supply_app.{table}")
        print(f"supply_app.{table}: {cursor.fetchone()[0]} rows")

connection.close()
print("Source database is ready.")
