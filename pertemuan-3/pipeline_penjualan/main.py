from extract import extract
from load import load
from transform import transform

df = extract("data/penjualan.csv")
per_kota = transform(df)
load(per_kota, "penjualan_per_kota.csv")

print("Pipeline selesai!")
print(per_kota)
