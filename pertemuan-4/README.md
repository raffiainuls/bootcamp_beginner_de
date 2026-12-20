# Pertemuan 4 — Data Cleaning & Transformation

## Slide Presentasi

- [Bootcamp Data Engineering Nusacodes day4 (PDF)](./Bootcamp%20Data%20Engineering%20Nusacodes%20day4.pdf)

## Topik

Dari data kotor jadi data siap analisis: cleaning, arsitektur data, dan pemodelan tabel.

## Subtopik / Materi

| No | Bagian | Isi |
|---|---|---|
| 01 | Cleaning & Transformasi | Apa itu cleaning dan transformation, plus contoh sebelum dan sesudah |
| 02 | Arsitektur Data Modern | Data warehouse, data lake, lakehouse, serta Snowflake vs Databricks |
| 03 | Tabel Dimensional | Fact, dimension, bridge, junk, dan aggregate table |
| 04 | Pemodelan Skema Data | Star, snowflake, galaxy, One Big Table, dan medallion architecture |

## Isi Folder

| File | Isi |
|---|---|
| `data/penjualan_mentah.csv` | Data mentah dari slide "sebelum dan sesudah cleaning" |
| `contoh_cleaning.py` | Kode pandas yang mengubah data mentah itu jadi data bersih |
| `studi_kasus_pemodelan_data.xlsx` | Studi kasus Kedai Nusa: data mentah dimodelkan jadi fact, dimension, bridge, junk, aggregate, star, snowflake, galaxy, dan One Big Table |

---

## 01 — Data Cleaning & Transformation

Mencuci dan memasak data sebelum disajikan.

### Data Cleaning = Mencuci Bahan Sebelum Dimasak

Data dari sumber jarang langsung bersih: ada yang dobel, kosong, salah ketik, atau formatnya beda-beda. Cleaning artinya membereskan semua itu supaya datanya bisa dipercaya.

| Masalah | Contoh | Cara membereskan |
|---|---|---|
| 1. Data dobel | Transaksi yang sama tercatat dua kali | Buang salah satunya |
| 2. Data kosong | Kolom produk tidak terisi | Isi nilai pengganti atau buang barisnya |
| 3. Format beda | `" bandung"`, `"BANDUNG"`, dan `"Bandung"` | Seragamkan jadi `"Bandung"` |
| 4. Tipe salah | Harga tersimpan sebagai teks `"15.000"` | Ubah jadi angka `15000` |

Ingat day 3: `drop_duplicates()`, `fillna()`, dan `str.strip()` itu contoh cleaning.

Data kotor bikin laporan salah. Istilahnya **garbage in, garbage out**: sampah masuk, sampah keluar.

### Data Transformation = Memasak Bahan

Setelah bersih, bentuk datanya diolah sesuai kebutuhan: digabung, dihitung, atau diringkas. Hasilnya tabel yang langsung bisa dipakai untuk laporan.

1. **Gabung tabel** — tabel transaksi digabung dengan tabel produk supaya nama produknya ikut muncul (join).
2. **Hitung kolom baru** — bikin kolom `total` dari jumlah × harga.
3. **Ringkas data** — ribuan transaksi diringkas jadi total penjualan per kota per bulan (agregasi).
4. **Pecah kolom** — tanggal `2026-12-01` dipecah jadi tahun, bulan, dan hari.

Ingat day 3: `groupby()` untuk menghitung total per kota itu contoh transformation.

**Bedanya:** cleaning membuat data jadi **benar**, transformation membuat data jadi **berguna**.

### Contoh: Sebelum dan Sesudah Cleaning

**Sebelum** — data mentah dari sumber ([`data/penjualan_mentah.csv`](./data/penjualan_mentah.csv)):

| id | kota | produk | harga |
|---|---|---|---|
| 1 | `" bandung"` | Kopi | `"25.000"` |
| 2 | JAKARTA | (kosong) | 15000 |
| 2 | JAKARTA | (kosong) | 15000 |
| 3 | Surabaya | Roti | 12000 |

**Sesudah** — data bersih:

| id | kota | produk | harga |
|---|---|---|---|
| 1 | Bandung | Kopi | 25000 |
| 2 | Jakarta | Lainnya | 15000 |
| 3 | Surabaya | Roti | 12000 |

| Yang dibereskan | Perubahan |
|---|---|
| Kota | `" bandung"` → Bandung, JAKARTA → Jakarta |
| Produk kosong | Diisi Lainnya |
| Baris dobel | Baris id 2 yang kedua dibuang |
| Harga | Teks `"25.000"` → angka 25000 |

Kodenya ada di [`contoh_cleaning.py`](./contoh_cleaning.py):

```python
import pandas as pd

# Raw data straight from the source; harga is read as text, exactly as the source sends it
df = pd.read_csv("data/penjualan_mentah.csv", dtype={"harga": str})

df = df.drop_duplicates()                                   # duplicate rows
df["produk"] = df["produk"].fillna("Lainnya")               # empty product
df["kota"] = df["kota"].str.strip().str.title()             # inconsistent city names
df["harga"] = df["harga"].str.replace(".", "", regex=False).astype(int)  # text -> number
```

Jalankan dari folder `pertemuan-4` (atau salin isinya ke Google Colab seperti di day 3):

```bash
pip install pandas
python contoh_cleaning.py
```

Setelah bersih, baru data siap di-transform: digabung, dihitung, dan diringkas.

---

## 02 — Arsitektur Data Modern

Di mana data disimpan: warehouse, lake, dan lakehouse.

### Data Warehouse

**Intinya:** terstruktur dan terpusat.

| Aspek | Penjelasan |
|---|---|
| Format | Data terstruktur sempurna |
| Skema | Validasi ketat saat penulisan |
| Fokus | Analitik BI operasional rutin |
| Karakteristik | Performa query sangat tinggi |
| Kelemahan | Biaya penyimpanan sangat mahal |

### Data Lake

**Intinya:** mentah dan skalabel.

| Aspek | Penjelasan |
|---|---|
| Format | Segala tipe data mentah |
| Skema | Validasi longgar saat pembacaan |
| Fokus | Eksplorasi machine learning |
| Karakteristik | Kapasitas objek sangat murah |
| Kelemahan | Rawan menjadi "rawa data" (data swamp) |

### Dilema Dua Sistem

Memisahkan BI (warehouse) dan AI (data lake) menciptakan masalah baru:

1. **Silo data** — data terpecah dan terpisah.
2. **Biaya ganda** — beban infrastruktur berganda.
3. **Kompleksitas** — pipeline integrasi sangat rumit.

### Data Lakehouse

**Intinya:** menyatukan dua dunia berbeda.

| Aspek | Penjelasan |
|---|---|
| Konsep | Storage murah plus tata kelola |
| Format | Apache Iceberg atau Delta Lake |
| Keamanan | Dukungan penuh transaksi ACID |
| Hasil | Satu wadah analitik sentral |

### Komparasi Langsung

| Aspek | Data Warehouse | Data Lake | Data Lakehouse |
|---|---|---|---|
| Tipe data | Terstruktur saja | Semua variasi format | Semua variasi format |
| Skala biaya | Sangat mahal | Sangat terjangkau | Sangat terjangkau |
| Transaksi ACID | Terjamin | Tidak mendukung | Terjamin |
| Performa SQL | Sangat kilat | Sangat lambat | Sangat kilat |
| Dominasi target | BI & pelaporan | Machine learning | BI & AI gabungan |

### Kapan Menggunakan Apa?

| Pilihan | Cocok untuk |
|---|---|
| Warehouse | Target dashboard harian; metrik bisnis krusial |
| Data lake | Tumpukan log mentah; sains data |
| Lakehouse | Integrasi BI dan AI; efisiensi biaya infrastruktur |

Ringkasnya: warehouse untuk laporan rutin, data lake untuk data mentah dan machine learning, lakehouse untuk keduanya.

### Snowflake vs Databricks

Dua arsitektur modern dalam ekosistem lakehouse.

**Snowflake** — penguasa analitik instan dan berbagi data.

- **Paradigma:** gudang data relasional terkelola penuh.
- **Bahasa utama:** SQL.
- **Operasional:** bebas konfigurasi infrastruktur kluster.
- **Target pengguna:** analis data dan business intelligence.
- **Format terbuka:** mengadopsi Apache Iceberg.

**Databricks** — pelopor arsitektur data lakehouse terpadu.

- **Paradigma:** penyatuan data lake berbasis mesin Spark.
- **Bahasa utama:** Python, Scala, R, dan SQL.
- **Keunggulan:** pemrosesan streaming dan komputasi masif.
- **Target pengguna:** data scientist dan data engineer.
- **Format terbuka:** pencipta ekosistem Delta Lake.

| Aspek fokus | Snowflake | Databricks |
|---|---|---|
| Pengguna utama | Analis bisnis & BI | Data scientist & engineer |
| Kemudahan operasional | Otomatis & terkelola | Membutuhkan keahlian teknis |
| Kekuatan inti | Query SQL interaktif kilat | Pelatihan machine learning |
| Arsitektur dasar | Data warehouse murni | Data lakehouse adaptif |
| Format bawaan | Apache Iceberg (integrasi) | Delta Lake (native) |

**Pilih Snowflake jika:**

- Kebutuhan utama adalah pelaporan dashboard BI.
- Tim mayoritas analis SQL.
- Tidak mau repot mengonfigurasi infrastruktur server.
- Butuh berbagi data ke pihak luar secara instan.

**Pilih Databricks jika:**

- Mengelola pipeline data streaming skala masif.
- Fokus utama pada pelatihan model AI.
- Tim punya keahlian rekayasa perangkat lunak.
- Butuh eksekusi kode Python terintegrasi.

---

## 03 — Komponen Tabel Dimensional

Peran fact, dimension, bridge, junk, dan aggregate table.

| No | Tabel | Peran |
|---|---|---|
| 01 | Fact table | Penyimpanan metrik kuantitatif |
| 02 | Dimension | Konteks deskriptif transaksi |
| 03 | Bridge table | Penanganan relasi banyak-ke-banyak |
| 04 | Junk dimension | Wadah penggabungan indikator |
| 05 | Aggregate | Ringkasan performa query |

### Fact Table

**Intinya:** pusat pencatatan nilai transaksi.

- **Fokus metrik:** menyimpan data angka yang bisa dihitung.
- **Foreign key:** penghubung langsung ke dimensi.
- **Volume baris:** pertumbuhan data masif.

Contoh `Fakta_Penjualan`:

| id_trx | id_produk | qty | total_harga |
|---|---|---|---|
| 1 | P01 | 2 | 50000 |
| 2 | P02 | 1 | 15000 |
| 3 | P01 | 3 | 75000 |

Gampangnya: fact table berisi kejadian yang bisa dihitung, misalnya transaksi penjualan.

### Dimension Table

**Intinya:** penyedia kriteria penyaringan.

- **Atribut teks:** deskripsi rinci bisnis.
- **Struktur kolom:** tabel lebar berisi teks.
- **Pertumbuhan:** penambahan baris relatif lambat.

Contoh `Dim_Produk`:

| id_produk | nama_produk | kategori | brand |
|---|---|---|---|
| P01 | Kopi Susu | Minuman | Nusa |
| P02 | Roti Coklat | Makanan | Nusa |
| P03 | Teh Manis | Minuman | Sari |

Gampangnya: dimension table menjawab **siapa, apa, di mana, dan kapan** dari sebuah transaksi.

### Bridge Table

**Intinya:** penghubung relasi banyak-ke-banyak (many-to-many).

- **Masalahnya:** satu transaksi memiliki banyak atribut. Contoh: satu klaim memiliki banyak diagnosis.
- **Solusinya:** bridge table menghubungkan pasangan kunci tanpa merusak grain (tingkat detail) tabel fakta.

### Junk Dimension

**Intinya:** penyederhanaan kumpulan indikator dan flag.

1. **Penggabungan flag** — kombinasi status transaksi disimpan di satu tabel.
2. **Reduksi kunci** — jumlah kolom foreign key di tabel fakta berkurang.
3. **Pembersihan skema** — struktur tabel fakta jadi rapi.

### Aggregate Table

**Intinya:** hasil ringkasan yang sudah dihitung lebih dulu.

- **Pra-kalkulasi** — hasil agregasi tersimpan, tidak dihitung ulang setiap dashboard dibuka.
- **Beban ringan** — komputasi dan memori server berkurang.
- Dashboard analitik bisa sekitar 10x lebih cepat.

### Ringkasan Peran Tabel

| Tipe tabel | Fungsi utama | Karakteristik data |
|---|---|---|
| Fact table | Menyimpan angka | Banyak baris, sempit |
| Dimension table | Menyimpan teks | Sedikit baris, lebar |
| Bridge table | Menghubungkan M:N | Kumpulan pasangan kunci |
| Junk dimension | Menyimpan status | Kombinasi flag |
| Aggregate table | Menyimpan rangkuman | Ukuran data ringkas |

---

## 04 — Pemodelan Skema Data

Menyeimbangkan kompleksitas, ruang penyimpanan, dan kecepatan query analitik.

### Star Schema — Standar Industri

- **Arsitektur:** satu fakta dikelilingi dimensi.
- **Lompatan:** hanya satu JOIN per dimensi.
- **Kelebihan:** query sangat cepat.
- **Desain:** intuitif untuk pengguna bisnis.
- **Use case:** pelaporan penjualan ritel harian; query dashboard cepat karena relasinya sedikit.

```text
                 Dim_Waktu
                 (id_waktu, tanggal, bulan, tahun)
                      |
Dim_Produk ---- Fakta_Penjualan ---- Dim_Toko
(id_produk,     (id_trx, id_waktu,   (id_toko,
 nama_produk,    id_produk, id_toko,  nama_toko,
 kategori_brand) id_pelanggan,        kota_lokasi)
                 qty, total_harga)
                      |
                 Dim_Pelanggan
                 (id_pelanggan, nama, segmen_usia)
```

### Snowflake Schema — Optimalisasi Penyimpanan

- **Arsitektur:** dimensi dipecah lagi jadi sub-dimensi.
- **Normalisasi:** data yang berulang dihapus.
- **Kelebihan:** menghemat ruang penyimpanan.
- **Kelemahan:** query lebih lambat karena banyak JOIN.
- **Use case:** database perbankan/asuransi lama (on-premise) yang menyimpan hierarki wilayah agen dengan kapasitas penyimpanan terbatas.

```text
Dim_Kategori -- Dim_Produk -- Fakta_Penjualan -- Dim_Lokasi -- Dim_Kota
(id_kategori,   (id_produk,   (id_trx,            (id_lokasi,   (id_kota,
 nama_kategori)  id_kategori,  id_produk,           id_kota,      provinsi,
                 nama_item)    id_lokasi,           alamat_jalan) negara)
                               pendapatan)
```

### Galaxy Schema — Skala Enterprise

- **Arsitektur:** beberapa tabel fakta sekaligus (konstelasi).
- **Integrasi:** fakta berbagi dimensi yang sama (conformed dimension).
- **Kelebihan:** analisis lintas proses bisnis.
- **Kelemahan:** desain sangat kompleks.
- **Use case:** analisis logistik rantai pasok, melacak satu produk dari perakitan, pengiriman, hingga penjualan.

```text
Dim_Kasir -- Fakta_Penjualan -- Dim_Waktu (shared) -- Fakta_Pengiriman -- Dim_Kurir
                     \                                   /
                      ------- Dim_Produk (shared) -------
```

### One Big Table (OBT) — Evolusi Cloud Modern

- **Arsitektur:** semua kolom disatukan dalam satu tabel (denormalisasi penuh).
- **Lompatan:** tanpa operasi JOIN sama sekali.
- **Target:** database kolumnar modern.
- **Kelemahan:** data berulang (redundan) sangat banyak.
- **Use case:** dashboard analitik di Google BigQuery / ClickHouse yang dirancang untuk BI tools.

Contoh kolom `OBT_Dataset_Penjualan`: `id_trx`, `tanggal_beli`, `bulan_beli`, `tahun_beli`, `nama_produk`, `kategori_produk`, `brand_produk`, `nama_toko`, `kota_toko`, `provinsi_toko`, `nama_pelanggan`, `usia_pelanggan`, `status_member`, `nama_kasir`, `jenis_pembayaran`, `qty`, `total_harga`. Semua relasi dimensi disatukan, 0 JOIN dibutuhkan.

### Matriks Karakteristik

| Skema | Kecepatan query | Redundansi data | Kompleksitas desain |
|---|---|---|---|
| Star schema | **Tinggi** | Sedang | Rendah |
| Snowflake schema | Rendah | **Sangat rendah** | Sedang |
| Galaxy schema | Sedang | Sedang | Sangat tinggi |
| One Big Table (OBT) | **Sangat tinggi** | Sangat tinggi | **Sangat rendah** |

Huruf tebal menandai nilai yang paling menguntungkan di kolom itu.

### Medallion Architecture: Data Naik Kualitas dari Bronze ke Gold

Layer membantu memisahkan data mentah, data bersih, dan data siap bisnis.

| Layer | Isi | Tanggung jawab |
|---|---|---|
| **Bronze** | Raw ingest | Pertahankan data sumber apa adanya |
| **Silver** | Clean + validate | Integrasi dan standardisasi |
| **Gold** | Data mart + aggregate | Siap dashboard dan ML |

Tidak harus selalu tiga tabel. Yang penting, tanggung jawab tiap layer jelas.

### Cleaning Menjadi Fondasi Model Analitik

Tahap awal menentukan kualitas data yang masuk ke warehouse atau lakehouse.

**Alur end-to-end:** CSV / API (sumber) → Bronze (raw) → Silver (clean) → Gold (model) → BI / ML (konsumsi).

**Quality gates (cek kualitas data):** schema · missing values · duplicate · type · grain · join key.

Cleaning yang kita bahas di awal sesi terjadi di layer **Silver**.

---

## Studi Kasus: Pemodelan Data Kedai Nusa

Praktik untuk bagian 03 dan 04. Satu tabel transaksi mentah dimodelkan langkah demi langkah, satu konsep per sheet.

- File Excel: [`studi_kasus_pemodelan_data.xlsx`](./studi_kasus_pemodelan_data.xlsx)
- Versi Google Sheets: [Studi Kasus Pemodelan Data - Kedai Nusa (day 4)](https://docs.google.com/spreadsheets/d/1gccNGVvNtfoNTt7WdFBYbDs3u3SoG8EHlhtl0yIpUi8/edit)

Ceritanya: Kedai Nusa punya 3 toko kopi (2 di Bandung, 1 di Jakarta). Aplikasi kasirnya mengekspor 8 transaksi ke satu tabel lebar. Datanya sengaja sedikit supaya setiap tabel muat satu layar. Semua data fiktif.

| Sheet | Konsep | Pertanyaan yang dijawab |
|---|---|---|
| `1_Raw_Transaksi` | Data mentah | Seperti apa data sebelum dimodelkan, dan apa masalahnya? |
| `2_Fact_Table` | Fact table | Angka apa yang dicatat untuk setiap transaksi? |
| `3_Dimension` | Dimension table | Siapa, apa, di mana, dan kapan transaksi terjadi? |
| `4_Bridge_Table` | Bridge table | Bagaimana mencatat satu transaksi yang memakai dua promo? |
| `5_Junk_Dimension` | Junk dimension | Ke mana flag kecil seperti metode bayar dan channel disimpan? |
| `6_Aggregate` | Aggregate table | Bagaimana dashboard harian tidak menghitung ulang semua transaksi? |
| `7_Star_Schema` | Star schema | Bagaimana semua tabel di atas terhubung? |
| `8_Snowflake_Schema` | Snowflake schema | Bagaimana kalau dimension dipecah lagi supaya tidak ada teks dobel? |
| `9_Galaxy_Schema` | Galaxy schema | Bagaimana kalau ada proses bisnis kedua (pengiriman)? |
| `10_One_Big_Table` | One Big Table | Bagaimana kalau semua kolom disatukan supaya tanpa join? |
| `11_Perbandingan` | Perbandingan | Pertanyaan yang sama dijawab dengan tiap model: apa bedanya? |

Hampir semua tabel hasil dibangun dengan rumus dari sheet sebelumnya. Klik sebuah sel untuk melihat asal angkanya. Di sheet `11_Perbandingan`, ganti nama kota di sel kuning: total penjualan dari raw, star schema, snowflake schema, dan OBT selalu sama, yang berbeda hanya jumlah join-nya.
