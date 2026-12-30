import os

import pandas as pd
from sqlalchemy import create_engine, text

# Connection address: driver, user, password, host, port, database name.
# Real code keeps it outside the script; the default matches docker-compose.yml.
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://peserta:rahasia@localhost:5432/bootcamp_db",
)
engine = create_engine(DATABASE_URL)

# Step 1: test the connection
with engine.connect() as conn:
    print("Koneksi berhasil!")

# Step 2 (Extract): read a query result into a DataFrame
query = """
SELECT entity_id, SUM(qty_on_hand) AS total
FROM bootcamp.stocks
WHERE material_id = 1000 AND activity_id = 1
GROUP BY entity_id
ORDER BY entity_id;
"""
# SUM in PostgreSQL returns NUMERIC; dtype asks pandas to keep whole numbers (800, not 800.0)
df = pd.read_sql(query, engine, dtype={"total": "int64"})
print("\nSaldo material 1000 per entity_id:")
print(df)

# Step 3: the same query for one entity, value sent through params (safe from SQL injection)
query_one = text("""
SELECT entity_id, SUM(qty_on_hand) AS total
FROM bootcamp.stocks
WHERE material_id = 1000 AND activity_id = 1
  AND entity_id = :entity_id
GROUP BY entity_id;
""")
df_one = pd.read_sql(query_one, engine, params={"entity_id": 3}, dtype={"total": "int64"})
print("\nSaldo untuk entity_id 3 saja:")
print(df_one)

# Step 4 (Transform + Load): add a label, then save as a new table
df["label"] = "Tersedia"
df.loc[df["total"] == 0, "label"] = "Kosong"
df.to_sql(
    "stock_summary",
    engine,
    schema="bootcamp",
    if_exists="replace",
    index=False,
)

print("\nIsi tabel bootcamp.stock_summary:")
print(pd.read_sql("SELECT * FROM bootcamp.stock_summary ORDER BY entity_id;", engine))
