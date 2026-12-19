import pandas as pd

# Raw data straight from the source; harga is read as text, exactly as the source sends it
df = pd.read_csv("data/penjualan_mentah.csv", dtype={"harga": str})
print("Sebelum cleaning:")
print(df)

# Problem 1: duplicate rows -> drop the second copy
df = df.drop_duplicates()

# Problem 2: empty product -> fill with a replacement value
df["produk"] = df["produk"].fillna("Lainnya")

# Problem 3: inconsistent city names -> trim spaces, then Title Case
df["kota"] = df["kota"].str.strip().str.title()

# Problem 4: price stored as text "25.000" -> number 25000
df["harga"] = df["harga"].str.replace(".", "", regex=False).astype(int)

print("\nSesudah cleaning:")
print(df)

df.to_csv("penjualan_bersih.csv", index=False)
