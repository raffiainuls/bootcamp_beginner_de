# Tugas 3: Python untuk Pengolahan Data
#
# Isinya sama dengan tugas3.ipynb, tapi dalam bentuk script .py.
# Kamu tidak perlu menulis program dari nol. Kodenya sudah lengkap.
#
# Cara mengerjakan:
#   1. Buka terminal, lalu jalankan:
#        cd pertemuan-3
#        pip install pandas
#        python tugas3.py
#   2. Cocokkan hasil di terminal dengan kode di setiap langkah.
#   3. Di baris yang ada tulisan UBAH DI SINI, ganti angkanya atau tulisannya,
#      simpan file-nya, lalu jalankan lagi.
#   4. Di dokumen tugasmu, jelaskan setiap langkah pakai kata-katamu sendiri.
#      Pertanyaan pemandunya ada di baris "Untuk dokumenmu".


# ============================================================
# Langkah 0: Siapkan data contoh
# ============================================================
# Bagian ini hanya membuat file contoh bernama penjualan.csv.
# Isinya catatan penjualan sebuah toko di 3 kota.
# Tidak perlu dipahami dulu.
print("--- Langkah 0: Siapkan data contoh ---")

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
2026-12-03,Jakarta,Kopi,2,25000
"""

with open("penjualan.csv", "w") as f:
    f.write(data)

print("File penjualan.csv sudah dibuat!")


# ============================================================
# Langkah 1: Panggil pandas
# ============================================================
# pandas adalah alat untuk mengolah tabel, seperti Excel di dalam Python.
# pd adalah nama panggilan pendeknya.

import pandas as pd


# ============================================================
# Langkah 2 (Extract): Baca file dan intip isinya
# ============================================================
# Untuk dokumenmu: apa yang ditampilkan head()?
# Ada berapa baris dan kolom menurut shape?
print("--- Langkah 2: Baca file dan intip isinya ---")

df = pd.read_csv("penjualan.csv")
print(df.head())

print(df.shape)

df.info()    # info() langsung tampil sendiri, tidak perlu print()

# Untuk dokumenmu: lihat hasil info(). Kolom mana yang jumlah datanya
# kurang dari 10? Artinya apa?


# ============================================================
# Langkah 3: Pilih kolom dan saring baris
# ============================================================
print("--- Langkah 3: Pilih kolom dan saring baris ---")

print(df[["kota", "harga"]])

# UBAH DI SINI: ganti angka 3 dengan angka lain, lalu jalankan lagi
print(df[df["jumlah"] >= 3])

# Untuk dokumenmu: setelah angkanya kamu ganti, berapa baris yang muncul?
# Kenapa bisa berubah?


# ============================================================
# Langkah 4 (Transform): Bersihkan data
# ============================================================
# Data ini punya 3 masalah:
#   1. Ada baris yang dobel (sama persis).
#   2. Ada produk yang kosong.
#   3. Penulisan kota tidak seragam: "Bandung", " bandung", "SURABAYA".
print("--- Langkah 4: Bersihkan data ---")

df = df.drop_duplicates()                             # buang baris dobel
df["produk"] = df["produk"].fillna("Lainnya")         # isi produk kosong
df["kota"] = df["kota"].str.strip().str.title()       # rapikan nama kota

print(df.shape)
print(df)

# Untuk dokumenmu: bandingkan dengan tabel di Langkah 2. Apa saja yang berubah?
# Sekarang ada berapa baris?

# UBAH DI SINI: ganti "Jakarta" dengan "Bandung" atau "Surabaya"
print(df[df["kota"] == "Jakarta"])


# ============================================================
# Langkah 5 (Transform): Hitung total per kota
# ============================================================
# groupby itu seperti pivot table di Excel: kelompokkan per kota,
# lalu jumlahkan.
print("--- Langkah 5: Hitung total per kota ---")

df["total"] = df["jumlah"] * df["harga"]
per_kota = df.groupby("kota")["total"].sum()
print(per_kota)

# Untuk dokumenmu: kota mana yang penjualannya paling besar?
#
# Bonus (tidak wajib): ganti sum() menjadi count(), jalankan lagi,
# lalu jelaskan apa bedanya.


# ============================================================
# Langkah 6 (Load): Simpan hasilnya
# ============================================================
print("--- Langkah 6: Simpan hasilnya ---")

per_kota.to_csv("penjualan_per_kota.csv")
df.to_csv("penjualan_bersih.csv", index=False)
print("Hasil sudah disimpan!")

# File penjualan_per_kota.csv dan penjualan_bersih.csv muncul di folder
# tempat kamu menjalankan script ini.
#
# Untuk dokumenmu: di script ini, bagian mana yang termasuk E, T, dan L?
#
# Selesai! Jangan lupa kumpulkan dokumen penjelasanmu.
