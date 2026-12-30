# Pertemuan 3 — Python untuk Pengolahan Data

## Slide Presentasi

- [Bootcamp Data Engineering Nusacodes day3 (PDF)](./Bootcamp%20Data%20Engineering%20Nusacodes%20day3.pdf)

## Link Google Colab

| Notebook | Buka di Colab | Versi `.py` |
|---|---|---|
| Materi day 3 | [Buka `materi_day3.ipynb`](https://colab.research.google.com/github/raffiainuls/bootcamp_beginner_de/blob/main/pertemuan-3/materi_day3.ipynb) | [`materi_day3.py`](./materi_day3.py) |
| Tugas 3 | [Buka `tugas3.ipynb`](https://colab.research.google.com/github/raffiainuls/bootcamp_beginner_de/blob/main/pertemuan-3/tugas3.ipynb) | [`tugas3.py`](./tugas3.py) |

Setelah notebook terbuka, klik **File → Save a copy in Drive** dulu supaya perubahanmu tersimpan. Data `penjualan.csv` dibuat oleh sel di dalam notebook, jadi tidak perlu upload apa pun.

Versi `.py` isinya sama, untuk yang mau menjalankan di laptop:

```bash
cd pertemuan-3
pip install pandas
python materi_day3.py
```

## Topik

Dari nol: kenalan dengan Python sampai mengolah tabel pakai pandas.

## Subtopik / Materi

| No | Bagian | Isi |
|---|---|---|
| 01 | Kenalan dengan Python | Python itu apa, file `.py` vs `.ipynb`, Google Colab, dan pemakaiannya di dunia kerja |
| 02 | Dasar Python | Variabel, tipe data, list, dictionary, `if`, `for`, dan fungsi |
| 03 | Mengolah Data dengan pandas | Library, baca, intip, saring, bersihkan, kelompokkan, dan simpan tabel |
| 04 | Mini ETL, Kuis & Tugas | Menggabungkan semuanya jadi ETL kecil, kenalan dengan error, dan tugas |

## Isi Folder

| File | Isi |
|---|---|
| `materi_day3.ipynb` | Semua contoh kode dari slide, urut dari atas ke bawah, untuk diikuti di Google Colab |
| `materi_day3.py` | Isi yang sama dengan `materi_day3.ipynb`, dalam bentuk script untuk dijalankan di laptop |
| `data/penjualan.csv` | Data penjualan contoh (10 baris) yang dipakai sepanjang sesi |
| `mini_etl.py` | Mini ETL dari slide dalam bentuk satu file `.py` |
| `pipeline_penjualan/` | Mini ETL yang sama, dipecah jadi `extract.py`, `transform.py`, `load.py`, dan `main.py` seperti project di kantor |
| `tugas3.ipynb` | Notebook Tugas 3 untuk dibuka di Google Colab |
| `tugas3.py` | Isi yang sama dengan `tugas3.ipynb`, dalam bentuk script untuk dijalankan di laptop |

---

## 01 — Kenalan dengan Python

### Ingat Lagi: E-T-L dari Day 2

| Langkah | Artinya |
|---|---|
| **E — Extract: ambil** | Ambil data dari sumbernya: database, file, atau API. |
| **T — Transform: olah** | Bersihkan dan rapikan datanya supaya siap dipakai. |
| **L — Load: simpan** | Simpan hasilnya ke tempat tujuan, misalnya gudang data. |

Hari ini kita belajar alat untuk mengerjakan ketiganya: Python. Di akhir sesi, kita bikin ETL kecil sendiri.

### Python itu Apa?

Python adalah bahasa untuk ngobrol sama komputer. Komputer itu seperti asisten yang sangat rajin tapi sangat polos: dia melakukan persis apa yang kamu tulis, baris demi baris, dari atas ke bawah. Tidak lebih, tidak kurang.

Kode itu seperti resep masakan: ditulis langkah demi langkah, lalu dijalankan berurutan.

```python
# lines starting with # are notes,
# the computer does not run them
print("Halo, data!")
print(1 + 2)
```

Hasil:

```text
Halo, data!
3
```

`print()` artinya "tampilkan ke layar". Isi di dalam kurung yang akan ditampilkan.

### Excel vs Python

| | Excel | Python |
|---|---|---|
| Cara kerja | Klik-klik manual | Tulis langkahnya sekali dalam kode |
| Data besar | Jutaan baris jadi berat dan lambat | Kuat mengolah data besar |
| Besok diulang | Klik ulang dari awal | Tinggal jalankan lagi, bisa dijadwalkan otomatis |
| Dicek orang lain | Susah tahu langkah apa saja yang dilakukan | Semua langkah tertulis jelas di kode |

Excel tetap berguna. Python dipakai kalau pekerjaannya harus diulang terus atau datanya besar.

### Kenapa Data Engineer Pakai Python?

1. **Gampang dibaca** — perintahnya mirip bahasa Inggris sehari-hari: `print` (tampilkan), `if` (kalau), `for` (untuk setiap).
2. **Gratis** — tidak perlu beli lisensi. Siapa saja bisa install dan pakai.
3. **Alatnya banyak** — pandas untuk mengolah tabel, dlt untuk mengambil data, Airflow atau Dagster untuk menjadwalkan pipeline.
4. **Bisa jalan otomatis** — script bisa dijadwalkan jalan sendiri setiap pagi, tanpa perlu ditunggui.

Di dunia data, Python dan SQL adalah dua bahasa yang paling sering dipakai.

### Ekstensi File Python: `.py` dan `.ipynb`

Ekstensi adalah akhiran di nama file, setelah tanda titik. Dari akhiran itu komputer tahu jenis file dan aplikasi untuk membukanya: `laporan.xlsx` dibuka Excel, `materi.pdf` dibuka PDF reader. File Python punya dua jenis akhiran:

- **File `.py` — script: isinya kode saja.** File teks biasa, dijalankan sekaligus dari atas sampai bawah lewat perintah `python etl_penjualan.py`.

  ```python
  # content of etl_penjualan.py
  import pandas as pd
  df = pd.read_csv("penjualan.csv")
  print(df.shape)
  ```

- **File `.ipynb` — notebook: kode + catatan + hasil.** Singkatan dari IPython Notebook. Kodenya dipecah jadi sel-sel, dijalankan satu per satu, dan hasilnya ikut tersimpan.

  ```python
  df = pd.read_csv("penjualan.csv")
  df.shape
  ```

  Hasil sel: `(10, 5)`

Isi keduanya sama-sama kode Python. Bedanya ada di cara menyimpan dan cara menjalankannya.

### Bedanya `.py` dan `.ipynb`

| | `.py` (script) | `.ipynb` (notebook) |
|---|---|---|
| Isi file | Kode saja, berupa teks biasa | Kode, catatan, dan hasil jadi satu file (format JSON) |
| Cara jalan | Sekaligus dari atas sampai bawah: `python nama_file.py` | Sel per sel, boleh diulang dan diubah kapan saja |
| Hasilnya | Tampil di terminal, tidak ikut tersimpan di file | Tampil di bawah sel dan ikut tersimpan di file |
| Dibuka pakai | VS Code, PyCharm, bahkan Notepad | Google Colab, Jupyter, VS Code |
| Cocok untuk | Program yang jalan otomatis, misalnya pipeline data | Belajar, coba-coba, dan eksplorasi data |

Hari ini kita pakai `.ipynb` di Colab karena paling enak untuk belajar: tulis sedikit, jalankan, langsung lihat hasilnya.

### Google Colab itu Apa?

Colab (Colaboratory) adalah layanan gratis dari Google untuk menulis dan menjalankan file `.ipynb` di dalam browser. Kodenya jalan di komputer milik Google, bukan di laptopmu. Gampangnya: Google Docs, tapi untuk kode Python.

- **Gratis** — cukup akun Google, tidak perlu bayar atau install aplikasi apa pun.
- **Tanpa install** — Python dan pandas sudah terpasang. Laptop kentang pun bisa.
- **Tersimpan di Drive** — file `.ipynb` otomatis masuk Google Drive dan bisa dibagikan lewat link.
- **Dua jenis sel** — `+ Code` untuk menulis kode, `+ Text` untuk catatan atau penjelasan.

Kalau Colab didiamkan lama, sesinya putus dan isi variabel hilang. Tinggal jalankan ulang semua sel dari atas: **Runtime → Run all**.

### Tempat Menulis Kode: Google Colab

1. **Buka Colab** — ketik `colab.research.google.com` di browser.
2. **Buat notebook** — login pakai akun Google, lalu klik **New notebook**.
3. **Ketik kode** — tulis kode di kotak yang disebut sel.
4. **Jalankan** — tekan **Shift + Enter**. Hasilnya muncul di bawah sel.

```python
print("Halo, Nusacodes!")
```

Hasil:

```text
Halo, Nusacodes!
```

Tidak perlu install apa pun. Cukup browser, internet, dan akun Google. Notebook tersimpan otomatis di Google Drive.

Untuk mengikuti sesi, buka [`materi_day3.ipynb` di Colab](https://colab.research.google.com/github/raffiainuls/bootcamp_beginner_de/blob/main/pertemuan-3/materi_day3.ipynb). Isinya semua contoh kode dari slide, urut dari atas ke bawah.

### Di Dunia Kerja: Pipeline Pakai File `.py`

1. **Coba di notebook** — cek data dan uji ide dulu di file `.ipynb`.
2. **Pindah ke `.py`** — kode yang sudah benar dirapikan jadi file `.py`.
3. **Simpan di Git** — setiap perubahan tercatat dan dicek rekan tim.
4. **Jalan terjadwal** — Airflow atau Dagster menjalankan file `.py` setiap hari.

Kenapa pakai `.py`?

- **Jalan sendiri** — dijalankan mesin, tanpa orang klik sel satu per satu.
- **Rapi di Git** — perubahan per baris kelihatan jelas.
- **Bisa dipakai ulang** — fungsi di satu file bisa di-import file lain.
- **Urutan pasti** — selalu dari atas ke bawah, tidak bisa lompat-lompat.

```text
# example project folder
pipeline_penjualan/
├── extract.py
├── transform.py
├── load.py
└── main.py

# run in the terminal:
python main.py
```

Contoh folder ini ada di [`pipeline_penjualan/`](./pipeline_penjualan/): isinya mini ETL dari bagian 04, dipecah per langkah. Jalankan dari folder `pertemuan-3`:

```bash
pip install pandas
python pipeline_penjualan/main.py
```

Notebook tetap dipakai di kantor untuk coba-coba dan analisis. Yang jalan setiap hari di server hampir selalu file `.py`.

---

## 02 — Dasar Python

Tujuh konsep kecil, satu per satu.

### Variabel = Kotak Berlabel

Labelnya adalah nama variabel, isinya adalah data. Mau pakai isinya? Panggil labelnya.

```python
nama = "Budi"
umur = 20
print(nama)
print(umur)
```

Hasil:

```text
Budi
20
```

- `nama = "Budi"` → simpan tulisan Budi ke kotak `nama`.
- `umur = 20` → simpan angka 20 ke kotak `umur`.
- `print(nama)` → tampilkan isi kotak `nama`.

Tanda `=` di Python artinya "simpan ke dalam kotak", bukan "sama dengan" seperti di matematika.

### Tipe Data = Jenis Isi Kotak

Isi kotak ada jenisnya: angka, tulisan, atau jawaban ya/tidak. Komputer perlu tahu jenisnya supaya tidak salah mengolah.

```python
harga = 15000      # int
berat = 2.5        # float
kota = "Bandung"   # str
lunas = True       # bool
print(type(kota))
```

Hasil: `<class 'str'>`

| Tipe | Isi |
|---|---|
| `int` | Angka bulat: 20, 15000 |
| `float` | Angka desimal: 2.5 (pakai titik, bukan koma) |
| `str` | Teks, selalu diapit tanda kutip: `"Bandung"` |
| `bool` | Hanya `True` atau `False` |

Angka di dalam tanda kutip itu teks: `"20" + "5"` hasilnya `"205"`, bukan 25.

### List = Daftar Belanja

Satu kotak berisi banyak barang yang berurutan. Urutannya dihitung mulai dari 0, bukan 1.

```python
belanja = ["telur", "beras", "gula"]
print(belanja[0])
print(len(belanja))
belanja.append("kopi")
print(belanja)
```

Hasil:

```text
telur
3
['telur', 'beras', 'gula', 'kopi']
```

- `belanja[0]` → ambil barang urutan pertama.
- `len(belanja)` → hitung ada berapa barang.
- `belanja.append("kopi")` → tambah barang di paling belakang.

List ditulis pakai kurung siku `[ ]`, isinya dipisah koma.

### Dictionary = Kartu Nama

Setiap isi punya label sendiri: nama Budi, kota Bandung. Isinya diambil lewat label, bukan lewat nomor urut.

```python
orang = {"nama": "Budi", "kota": "Bandung"}
print(orang["kota"])
orang["kota"] = "Jakarta"
print(orang["kota"])
```

Hasil:

```text
Bandung
Jakarta
```

- `orang["kota"]` → ambil isi yang labelnya `kota`.
- `orang["kota"] = "Jakarta"` → ganti isinya jadi Jakarta.

Satu baris di tabel mirip dictionary: nama kolom = label, isi sel = isinya.

### `if` = Kalau..., Maka...

Kalau hujan, bawa payung. Kalau tidak hujan, pakai topi. Komputer memilih jalan berdasarkan syarat yang kamu tulis.

```python
nilai = 75
if nilai >= 70:
    print("Lulus")
else:
    print("Coba lagi")
```

Hasil: `Lulus`

Jangan lupa titik dua (`:`) dan spasi menjorok di baris bawahnya. Dari jorokan itu Python tahu baris mana yang ikut `if`.

### `for` = Lakukan untuk Setiap...

Untuk setiap piring kotor, cuci. Kamu tidak menulis perintah cuci 10 kali: cukup tulis sekali, lalu diulang untuk setiap piring.

```python
harga = [10000, 25000, 5000]
total = 0
for h in harga:
    total = total + h
print(total)
```

Hasil: `40000`

- `for h in harga:` → ambil isi list satu per satu, sebut `h`.
- `total = total + h` → tambahkan ke total.
- `print(total)` → setelah selesai, tampilkan total.

Baris yang menjorok di bawah `for` akan diulang. `print(total)` tidak menjorok, jadi hanya jalan sekali di akhir.

### Fungsi = Resep yang Bisa Dipakai Ulang

Tulis resepnya sekali, beri nama, lalu pakai kapan saja. Bahan yang dimasukkan disebut parameter.

```python
def harga_diskon(harga, persen):
    potongan = harga * persen / 100
    return harga - potongan

print(harga_diskon(50000, 10))
```

Hasil: `45000.0`

- `def harga_diskon(...)` → buat resep bernama `harga_diskon`.
- `harga, persen` → bahan-bahannya (parameter).
- `return` → hasil akhir yang dikeluarkan.
- `harga_diskon(50000, 10)` → pakai resepnya.

`print()` dan `len()` juga fungsi, bedanya resepnya sudah disediakan Python. Hasilnya `45000.0` karena ada pembagian (`/`).

---

## 03 — Mengolah Data dengan pandas

### Library = Aplikasi Tambahan untuk Python

Mau edit foto di HP? Install aplikasinya dulu. Library juga begitu: kumpulan kode siap pakai buatan orang lain. Kita tidak perlu menulis semuanya dari nol, tinggal panggil lalu pakai.

```python
import math
akar = math.sqrt(16)
print(akar)
print(math.pi)
```

Hasil:

```text
4.0
3.141592653589793
```

- `import math` → panggil library `math` (bawaan Python).
- `akar = math.sqrt(16)` → pakai alat `sqrt` (akar kuadrat) milik `math`.
- `print(akar)` → tampilkan hasilnya.

Tanda titik (`.`) artinya "milik": `math.sqrt` = alat `sqrt` milik library `math`. Nanti `pd.read_csv` = alat `read_csv` milik pandas.

### Cara Pakai Library: Cari, Install, Import, Pakai

1. **Cari** — library Python dikumpulkan di [pypi.org](https://pypi.org), mirip Play Store.
2. **Install** — ketik `pip install pandas` di terminal. Cukup sekali per komputer.
3. **Import** — tulis `import pandas as pd` di baris paling atas file.
4. **Pakai** — panggil alatnya lewat nama panggilan: `pd.read_csv()`.

```python
import pandas as pd     # works
import pandaz as pd     # typo
```

Hasil baris kedua:

```text
ModuleNotFoundError: No module named 'pandaz'
```

`ModuleNotFoundError` muncul kalau nama library salah ketik atau library-nya belum di-install.

| Jenis | Contoh | Cara pakai |
|---|---|---|
| Library bawaan | `math`, `datetime` | Sudah ikut Python, langsung `import` |
| Library tambahan | `pandas`, `requests` | `pip install` dulu, baru `import` |

Di Colab, pandas sudah terpasang. Kalau butuh library lain, ketik `!pip install nama_library` di sel (tanda `!` artinya perintah terminal).

### Library yang Sering Dipakai Data Engineer

| Library | Kegunaan | Dipakai di |
|---|---|---|
| pandas | Baca, bersihkan, dan hitung tabel seperti di Excel | Pertemuan ini |
| requests | Mengambil data dari API di internet, misalnya data cuaca atau kurs | — |
| SQLAlchemy | Menyambungkan Python ke database seperti PostgreSQL | [Pertemuan 5](../pertemuan-5/) |
| Dagster | Menjadwalkan pipeline supaya jalan sendiri setiap hari | [Pertemuan 6](../pertemuan-6/) |

Semua library ini gratis, dan cara install-nya sama: `pip install nama_library`.

### pandas = Excel di dalam Python

pandas adalah library (alat tambahan) Python untuk mengolah tabel. Tabelnya disebut **DataFrame**: kolom ke samping, baris ke bawah, persis seperti sheet Excel.

```python
import pandas as pd
# pd = pandas nickname
```

Contoh DataFrame, 5 baris pertama [`data/penjualan.csv`](./data/penjualan.csv):

| | tanggal | kota | produk | jumlah | harga |
|---|---|---|---|---|---|
| 0 | 2026-12-01 | Bandung | Kopi | 2 | 25000 |
| 1 | 2026-12-01 | Jakarta | Teh | 1 | 15000 |
| 2 | 2026-12-01 | Surabaya | Roti | 4 | 12000 |
| 3 | 2026-12-02 | `" bandung"` | Kopi | 3 | 25000 |
| 4 | 2026-12-02 | Jakarta | NaN | 2 | 12000 |

Angka 0, 1, 2 di paling kiri disebut **index**: nomor baris otomatis dari pandas. `NaN` artinya kosong.

Kita pakai data ini sampai akhir sesi. Lihat baris 3 dan 4: ada `" bandung"` (spasi di depan, huruf kecil) dan produk kosong. Nanti kita bersihkan.

### Baca dan Intip Data

```python
df = pd.read_csv("penjualan.csv")
df.head()
df.shape
df.info()
```

Hasil `df.shape` dan sebagian `df.info()`:

```text
(10, 5)
 tanggal  10 non-null  object
 kota     10 non-null  object
 produk    9 non-null  object
 jumlah   10 non-null  int64
```

| Perintah | Artinya |
|---|---|
| `read_csv("...")` | Buka file CSV jadi tabel, simpan ke kotak `df` |
| `head()` | Intip 5 baris teratas |
| `shape` | Ukuran tabel: (jumlah baris, jumlah kolom) |
| `info()` | Daftar kolom, jenis isinya, dan berapa yang terisi |

Kenapa `produk` cuma 9? Dari 10 baris, ada 1 produk yang kosong. `info()` membantu menemukan masalah seperti ini.

**Tips:** di Colab, hanya baris terakhir dalam satu sel yang otomatis tampil. Taruh satu perintah per sel supaya semua hasilnya kelihatan.

### Pilih Kolom dan Saring Baris

```python
df["kota"]                 # one column
df[["kota", "harga"]]      # several columns (double square brackets)
df[df["jumlah"] >= 3]      # filter: rows where jumlah is 3 or more
```

Baca `df[ syarat ]` sebagai "ambil baris dari `df` yang memenuhi syarat", sama seperti fitur Filter di Excel. Tanda pembanding: `==` sama dengan, `!=` tidak sama, `>` lebih dari, `>=` lebih dari atau sama.

Hasil `df[df["jumlah"] >= 3]`:

| | tanggal | kota | produk | jumlah | harga |
|---|---|---|---|---|---|
| 2 | 2026-12-01 | Surabaya | Roti | 4 | 12000 |
| 3 | 2026-12-02 | `" bandung"` | Kopi | 3 | 25000 |
| 8 | 2026-12-03 | Bandung | Teh | 5 | 15000 |

`=` untuk menyimpan, `==` untuk membandingkan. Ini salah satu kesalahan yang paling sering dilakukan pemula.

### Bersihkan Data

```python
df = df.drop_duplicates()                          # drop duplicate rows
df["produk"] = df["produk"].fillna("Lainnya")      # fill empty products
df["kota"] = df["kota"].str.strip().str.title()    # tidy up city names
```

| Masalah | Perintah | Penjelasan |
|---|---|---|
| Baris dobel | `drop_duplicates()` | Baris Jakarta, Teh, 2 Desember muncul dua kali. Yang kedua dibuang. |
| Data kosong | `fillna("Lainnya")` | Produk yang kosong (`NaN`) diisi tulisan Lainnya. Untuk angka, bisa diisi 0. |
| Tulisan tidak seragam | `str.strip().str.title()` | `" bandung"` jadi `"Bandung"`, `"SURABAYA"` jadi `"Surabaya"`. `strip` membuang spasi, `title` merapikan huruf besar. |

Hasilnya: tabel dari 10 baris jadi 9 baris, tidak ada yang kosong, dan nama kota sudah seragam: Bandung, Jakarta, Surabaya.

Data di dunia nyata sering kotor. Membersihkan data adalah bagian penting dari Transform.

### Kelompokkan dan Hitung

Bayangkan menyortir struk belanja: struk dikumpulkan jadi tumpukan per kota, lalu setiap tumpukan dijumlahkan. Di Excel ini namanya pivot table.

```python
# new column: total = jumlah x harga
df["total"] = df["jumlah"] * df["harga"]
# group by city, then sum
per_kota = df.groupby("kota")["total"].sum()
print(per_kota)
```

Hasil:

```text
kota
Bandung     200000
Jakarta     119000
Surabaya     73000
Name: total, dtype: int64
```

Baca `groupby` sebagai "kelompokkan `df` per kota, ambil kolom `total`, lalu jumlahkan". Selain `sum()`, ada juga `mean()` (rata-rata), `count()` (hitung banyaknya), serta `max()` / `min()` (paling besar / paling kecil).

### Simpan Hasil + Contekan pandas

```python
per_kota.to_csv("penjualan_per_kota.csv")        # save the per-city result
df.to_csv("penjualan_bersih.csv", index=False)   # index=False: row numbers are not saved
```

| Perintah | Artinya |
|---|---|
| `pd.read_csv("file.csv")` | Buka file CSV jadi tabel |
| `df.head()` | Intip 5 baris teratas |
| `df.shape` / `df.info()` | Ukuran tabel / daftar kolom dan isinya |
| `df["kolom"]` | Ambil satu kolom |
| `df[df["kolom"] > 10]` | Saring baris sesuai syarat |
| `df.drop_duplicates()` / `fillna()` | Buang baris dobel / isi yang kosong |
| `df.groupby("kolom")["x"].sum()` | Kelompokkan, lalu jumlahkan |
| `df.to_csv("hasil.csv", index=False)` | Simpan tabel ke file CSV |

---

## 04 — Mini ETL, Kuis & Tugas

### Mini ETL pakai Python

Semua langkah tadi digabung jadi satu. Kodenya ada di [`mini_etl.py`](./mini_etl.py).

```python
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
```

| Langkah | Perintah | Artinya |
|---|---|---|
| E · Extract | `read_csv` | Ambil data dari file `penjualan.csv` |
| T · Transform | `drop_duplicates`, `fillna`, `str`, `groupby` | Bersihkan data, lalu hitung total per kota |
| L · Load | `to_csv` | Simpan hasilnya ke file baru |

Inilah ETL dari day 2 dalam bentuk kode. Pipeline sungguhan di kantor alurnya sama, hanya sumber dan tujuannya lebih besar.

Cara menjalankan di laptop (opsional, Colab sudah cukup untuk sesi ini):

```bash
cd pertemuan-3
pip install pandas
python mini_etl.py
```

### Error itu Wajar

| Error | Contoh pesan | Artinya | Cara membetulkan |
|---|---|---|---|
| `NameError` | `name 'totl' is not defined` | Ada nama yang belum pernah dibuat, biasanya salah ketik | Cek ejaan nama variabelnya |
| `KeyError` | `KeyError: 'Kota'` | Kolom atau label tidak ditemukan. Huruf besar dan kecil dianggap beda | Cek nama kolom dengan `df.columns` |
| `SyntaxError` | `unterminated string literal` | Cara menulisnya belum lengkap, misalnya lupa tanda kutip atau kurung tutup | Cek baris yang ditunjuk tanda `^` |
| `IndentationError` | `expected an indented block after 'if' statement` | Baris di bawah `if`, `for`, atau `def` tidak menjorok | Tambahkan 4 spasi di awal baris itu |

Error bukan berarti kamu gagal. Baca baris paling bawah pesan error dulu: di situ tertulis jenis error dan penyebabnya.

### Kuis: Tebak Hasilnya!

Tebak dulu di kepala atau tulis di kertas, baru cek jawabannya.

```python
# Question A
x = 5
x = x + 3
print(x)

# Question B
print("20" + "5")

# Question C
buah = ["apel", "jeruk", "duku"]
print(buah[1])

# Question D
n = 4
if n > 5:
    print("besar")
else:
    print("kecil")
```

<details>
<summary>Jawaban kuis</summary>

| Soal | Jawaban | Kenapa |
|---|---|---|
| A | `8` | `x` diisi 5, lalu ditambah 3 |
| B | `205` | Teks + teks = disambung |
| C | `jeruk` | Urutan mulai dari 0 |
| D | `kecil` | 4 tidak lebih dari 5 |

Soal B paling sering menjebak: angka di dalam tanda kutip adalah teks, jadi `+` menyambung, bukan menjumlah.

</details>

---

## Tugas

**Tugas 3: Jalankan dan Jelaskan.** Jalankan notebook Colab-nya, lalu jelaskan setiap langkah dalam satu dokumen.

1. **Buka notebook** — buka [`tugas3.ipynb` di Colab](https://colab.research.google.com/github/raffiainuls/bootcamp_beginner_de/blob/main/pertemuan-3/tugas3.ipynb), lalu klik **File → Save a copy in Drive** supaya punya salinan sendiri. Kalau link-nya bermasalah, download [`tugas3.ipynb`](./tugas3.ipynb) dari folder ini, lalu di Colab pilih **File → Upload notebook**.
2. **Jalankan sel satu per satu** — klik sel paling atas, tekan **Shift + Enter**, lanjut ke bawah. Perhatikan hasil yang muncul.
3. **Ubah hal kecil** — di sel bertanda `UBAH DI SINI`, ganti angka atau nama kotanya, jalankan lagi, lalu lihat bedanya.
4. **Tulis penjelasannya** — di dokumen, jelaskan tiap langkah pakai kata-katamu sendiri. Pertanyaan pemandunya ada di notebook.

**Bonus (tidak wajib):** di sel `groupby`, ganti `sum()` menjadi `count()`, jalankan lagi, lalu jelaskan apa bedanya.

### Pengumpulan

- **Yang dikumpulkan:** dokumen penjelasan + link notebook salinanmu.
- **Nama file:** `Tugas Day 3 - Nama Lengkap`.
- **Deadline:** diumumkan oleh mentor.
