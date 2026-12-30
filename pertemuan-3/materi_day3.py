# Materi Day 3: Python untuk Pengolahan Data
#
# Isinya sama dengan materi_day3.ipynb, tapi dalam bentuk script .py.
#
# Cara menjalankan di terminal:
#   cd pertemuan-3
#   pip install pandas
#   python materi_day3.py
#
# Bedanya dengan notebook: script jalan sekaligus dari atas sampai bawah,
# dan hasil hanya tampil kalau ditulis di dalam print().


# ============================================================
# 01 · Kode pertama kita
# ============================================================
# print() artinya "tampilkan ke layar".

print("--- 01 Kode pertama kita ---")

# lines starting with # are notes,
# the computer does not run them
print("Halo, data!")
print(1 + 2)

print("Halo, Nusacodes!")


# ============================================================
# 02 · Dasar Python
# ============================================================

# Variabel = kotak berlabel
# Tanda = artinya "simpan ke dalam kotak".
print("--- 02 Variabel ---")

nama = "Budi"
umur = 20
print(nama)
print(umur)


# Tipe data = jenis isi kotak
print("--- 02 Tipe data ---")

harga = 15000      # int
berat = 2.5        # float
kota = "Bandung"   # str
lunas = True       # bool
print(type(kota))

# numbers inside quotes are text: they get joined, not added
print("20" + "5")
print(20 + 5)


# List = daftar belanja
# Urutan dihitung mulai dari 0.
print("--- 02 List ---")

belanja = ["telur", "beras", "gula"]
print(belanja[0])
print(len(belanja))
belanja.append("kopi")
print(belanja)


# Dictionary = kartu nama
print("--- 02 Dictionary ---")

orang = {"nama": "Budi", "kota": "Bandung"}
print(orang["kota"])
orang["kota"] = "Jakarta"
print(orang["kota"])


# if = kalau..., maka...
# Jangan lupa titik dua (:) dan spasi menjorok.
print("--- 02 if ---")

nilai = 75
if nilai >= 70:
    print("Lulus")
else:
    print("Coba lagi")


# for = lakukan untuk setiap...
print("--- 02 for ---")

harga = [10000, 25000, 5000]
total = 0
for h in harga:
    total = total + h
print(total)


# Fungsi = resep yang bisa dipakai ulang
print("--- 02 Fungsi ---")

def harga_diskon(harga, persen):
    potongan = harga * persen / 100
    return harga - potongan

print(harga_diskon(50000, 10))


# ============================================================
# 03 · Mengolah data dengan pandas
# ============================================================

# Library = aplikasi tambahan untuk Python
# Library adalah kumpulan kode siap pakai buatan orang lain.
# Tanda titik (.) artinya "milik": math.sqrt = alat sqrt milik library math.
print("--- 03 Library ---")

import math
akar = math.sqrt(16)
print(akar)
print(math.pi)

# Library tambahan di-install dulu lewat terminal, bukan di dalam file ini:
#   pip install pandas
#
# Hapus tanda # di depan baris di bawah, lalu jalankan. Nama library salah
# ketik, jadi muncul ModuleNotFoundError. Setelah itu kembalikan tandanya.
# import pandaz as pd     # typo: ModuleNotFoundError


# Siapkan data contoh
# Bagian ini hanya membuat file contoh penjualan.csv (data yang sama dengan slide).
print("--- 03 Siapkan data contoh ---")

data = """tanggal,kota,produk,jumlah,harga
2026-12-01,Bandung,Kopi,2,25000
2026-12-01,Jakarta,Teh,1,15000
2026-12-01,Surabaya,Roti,4,12000
2026-12-02, bandung,Kopi,3,25000
2026-12-02,Jakarta,,2,12000
2026-12-02,Jakarta,Teh,2,15000
2026-12-02,Jakarta,Teh,2,15000
2026-12-03,SURABAYA,Kopi,1,25000
2026-12-03,Bandung,Teh,5,15000
2026-12-03,Jakarta,Kopi,2,25000"""

with open("penjualan.csv", "w") as f:
    f.write(data)
print("File penjualan.csv sudah dibuat!")


# Baca dan intip data
print("--- 03 Baca dan intip data ---")

import pandas as pd
# pd = pandas nickname
df = pd.read_csv("penjualan.csv")
print(df.head())

print(df.shape)

df.info()    # info() prints by itself, no print() needed


# Pilih kolom dan saring baris
# = untuk menyimpan, == untuk membandingkan.
print("--- 03 Pilih kolom dan saring baris ---")

print(df["kota"])

print(df[["kota", "harga"]])

print(df[df["jumlah"] >= 3])


# Bersihkan data
print("--- 03 Bersihkan data ---")

df = df.drop_duplicates()                          # drop duplicate rows
df["produk"] = df["produk"].fillna("Lainnya")      # fill empty products
df["kota"] = df["kota"].str.strip().str.title()    # tidy up city names
print(df)


# Kelompokkan dan hitung
print("--- 03 Kelompokkan dan hitung ---")

# new column: total = jumlah x harga
df["total"] = df["jumlah"] * df["harga"]
# group by city, then sum
per_kota = df.groupby("kota")["total"].sum()
print(per_kota)


# Simpan hasil
# File hasilnya muncul di folder tempat kamu menjalankan script ini.
print("--- 03 Simpan hasil ---")

per_kota.to_csv("penjualan_per_kota.csv")        # save the per-city result
df.to_csv("penjualan_bersih.csv", index=False)   # index=False: row numbers are not saved
print("Hasil sudah disimpan!")


# ============================================================
# 04 · Mini ETL pakai Python
# ============================================================
# Semua langkah tadi digabung jadi satu: Extract -> Transform -> Load.
# Versi yang berdiri sendiri ada di mini_etl.py.
print("--- 04 Mini ETL ---")

# E: Extract (read the data)
df = pd.read_csv("penjualan.csv")

# T: Transform (clean, then total per city)
df = df.drop_duplicates()
df["produk"] = df["produk"].fillna("Lainnya")
df["kota"] = df["kota"].str.strip().str.title()
df["total"] = df["jumlah"] * df["harga"]
per_kota = df.groupby("kota")["total"].sum()

# L: Load (save the result)
per_kota.to_csv("penjualan_per_kota.csv")
print(per_kota)


# Error itu wajar
# Hapus tanda # di depan salah satu baris di bawah, jalankan lagi, lalu baca
# baris paling bawah pesan error-nya. Kembalikan tanda # setelah selesai.
#
#   NameError        : ada nama yang belum pernah dibuat, biasanya salah ketik
#   KeyError         : kolom tidak ditemukan; huruf besar dan kecil dianggap beda
#   SyntaxError      : cara menulisnya belum lengkap, misalnya lupa tanda kutip
#   IndentationError : baris di bawah if, for, atau def tidak menjorok
#
# Di script .py, SyntaxError membuat seluruh file tidak jalan sama sekali,
# karena Python memeriksa tulisannya dulu sebelum menjalankan baris pertama.

# print(totl)          # NameError
# df["Kota"]            # KeyError
# print("halo)          # SyntaxError


# ============================================================
# Kuis: tebak hasilnya!
# ============================================================
# Tebak dulu di kertas, baru cocokkan dengan hasil di terminal.

print("--- Kuis A ---")
x = 5
x = x + 3
print(x)

print("--- Kuis B ---")
print("20" + "5")

print("--- Kuis C ---")
buah = ["apel", "jeruk", "duku"]
print(buah[1])

print("--- Kuis D ---")
n = 4
if n > 5:
    print("besar")
else:
    print("kecil")
