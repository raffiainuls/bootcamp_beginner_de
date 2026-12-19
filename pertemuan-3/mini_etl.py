import pandas as pd

# E: Extract (read the raw data)
df = pd.read_csv("data/penjualan.csv")

# T: Transform (clean, then total per city)
df = df.drop_duplicates()
df["produk"] = df["produk"].fillna("Lainnya")
df["kota"] = df["kota"].str.strip().str.title()
df["total"] = df["jumlah"] * df["harga"]
per_kota = df.groupby("kota")["total"].sum()

# L: Load (save the result)
per_kota.to_csv("penjualan_per_kota.csv")
print(per_kota)
