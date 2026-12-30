# Pertemuan 5 — Database & SQL Integration

## Slide Presentasi

- [Bootcamp Data Engineering Nusacodes day5 (PDF)](./Bootcamp%20Data%20Engineering%20Nusacodes%20day5.pdf)

## Topik

Dari menyimpan data di tabel PostgreSQL sampai menjalankan SQL dari Python.

## Subtopik / Materi

| No | Bagian | Isi |
|---|---|---|
| 01 | Kenalan dengan Database | Database, DBMS, SQL, dan jenis-jenis database |
| 02 | Struktur & Relasi Tabel | Tipe data, primary key, foreign key, dan `CREATE TABLE` |
| 03 | SELECT Dasar | Memilih kolom, `WHERE`, `NULL`, `ORDER BY`, dan `LIMIT` |
| 04 | Agregasi & JOIN | `COUNT`, `SUM`, `GROUP BY`, `HAVING`, dan macam-macam JOIN |
| 05 | Subquery & CTE | Query di dalam query, lalu `WITH` untuk query bertahap |
| 06 | SQL Integration | Koneksi Python ke PostgreSQL, `read_sql`, dan `to_sql` |

## Isi Folder

| File | Isi |
|---|---|
| `docker-compose.yml` | PostgreSQL 15 untuk latihan di laptop |
| `requirements.txt` | Library Python untuk bagian 06 |
| `postgres/ddl/postgres.sql` | DDL schema `bootcamp`: 19 tabel beserta relasinya |
| `postgres/load_to_postgres.py` | Membuat schema `bootcamp` lalu memuat datanya |
| `postgres/data_mini/` | Data mini yang sama persis dengan contoh di slide |
| `postgres/data_lengkap/` | Data generator yang lebih besar (sekitar 47 ribu baris) |
| `postgres/exercises/latihan.sql` | Soal latihan 1–7 |
| `postgres/exercises/kunci-jawaban.sql` | Kunci jawaban latihan 1–6 |
| `sql_integration.py` | Contoh SQL integration dari bagian 06 (jawaban latihan 7) |

---

## Persiapan

Di kelas, mentor memberikan info koneksi ke database kelas. Kalau mau latihan sendiri di laptop, jalankan PostgreSQL lewat Docker (lihat pertemuan 1).

### 1. Nyalakan PostgreSQL

Jalankan dari folder `pertemuan-5`:

```bash
docker compose up -d
```

| Info koneksi | Nilai |
|---|---|
| Host | `localhost` |
| Port | `5432` |
| Database | `bootcamp_db` |
| User | `peserta` |
| Password | `rahasia` |
| Schema | `bootcamp` |

Kalau muncul `port is already allocated`, berarti port 5432 sudah dipakai PostgreSQL lain di laptopmu. Matikan dulu PostgreSQL yang lain itu.

### 2. Siapkan Python

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Isi database

```bash
python postgres/load_to_postgres.py                  # mini data, same as the slides
python postgres/load_to_postgres.py --data lengkap   # bigger generator data
```

Loader membuat ulang schema `bootcamp`, membuat semua tabel lengkap dengan primary key dan foreign key, memuat CSV, lalu memeriksa bahwa saldo stok cocok dengan riwayat transaksi. Hasil akhirnya harus menulis `selisih stok vs ledger : 0`.

> **Perhatian:** loader menjalankan `DROP SCHEMA bootcamp CASCADE`, jadi semua isi schema `bootcamp` dihapus lalu dibuat ulang. Pakai hanya untuk database latihan.

Pakai **data mini** supaya hasil query sama persis dengan slide dan kunci jawaban. Data lengkap cocok untuk eksplorasi bebas; angka hasilnya akan berbeda.

### 4. Sambungkan DBeaver

1. Klik **New Database Connection** → pilih **PostgreSQL**.
2. Isi host, port, database, user, dan password sesuai tabel di atas, lalu **Test Connection**.
3. Buka **bootcamp_db → Schemas → bootcamp → Tables**.
4. Untuk melihat relasi antar tabel: klik kanan schema `bootcamp` → **View Diagram**.

---

## 01 — Kenalan dengan Database

### Database itu Apa?

Database adalah tempat menyimpan data dengan rapi supaya gampang dicari, ditambah, dan diubah. Bayangkan lemari arsip: lacinya adalah tabel, tiap map adalah baris, dan label di map adalah kolom.

| Istilah | Analogi | Penjelasan |
|---|---|---|
| **DBMS** | Petugas arsipnya | Software yang menjaga lemari, misalnya PostgreSQL atau MySQL. Dia yang menyimpan dan mengambilkan data. |
| **SQL** | Bahasa untuk minta data | Kita tidak membuka lemari sendiri. Kita tulis perintah SQL, lalu DBMS yang mengerjakan. |
| **Query** | Satu permintaan | "Tolong ambilkan semua puskesmas" kalau ditulis dalam SQL jadi satu query `SELECT`. |

Bedanya dengan Excel: Excel enak untuk ribuan baris. Database dibuat untuk jutaan baris, dipakai banyak orang sekaligus, dan datanya tetap konsisten.

### Jenis Database yang Sering Ditemui

| Jenis | Cocok untuk | Contoh |
|---|---|---|
| Relasional (OLTP) | Data aplikasi sehari-hari: transaksi, user, pesanan | PostgreSQL, MySQL, SQL Server |
| Analitik (OLAP) | Laporan dan analisis data yang sangat besar | ClickHouse, BigQuery, Snowflake |
| NoSQL dokumen | Data yang bentuknya fleksibel, tidak harus berkolom tetap | MongoDB |
| Key-value | Data sementara yang harus diambil super cepat | Redis |

Nyambung ke day 1: OLTP untuk mencatat transaksi, OLAP untuk menganalisis. Hari ini kita pakai PostgreSQL, database relasional.

### Alat yang Kita Pakai

1. **PostgreSQL** — database server tempat data disimpan. Bisa jalan di laptop (localhost) atau di server.
2. **DBeaver / pgAdmin** — aplikasi untuk menulis query SQL, menjalankannya, lalu melihat hasilnya sebagai tabel.
3. **Python** — menjalankan SQL dari kode, lalu hasilnya diolah dengan pandas. Inilah SQL integration.

Info koneksi yang dibutuhkan: host · port (PostgreSQL default 5432) · nama database · username · password. Simpan info koneksi di catatan pribadi; jangan dibagikan ke grup atau di-upload ke GitHub.

### Database, Schema, Tabel, dan Baris

| Istilah | Arti | Contoh kelas |
|---|---|---|
| Database | Wadah utama objek PostgreSQL | `bootcamp_db` |
| Schema | Namespace di dalam database | `bootcamp` |
| Tabel | Kumpulan baris dengan struktur sama | `bootcamp.stocks` |
| Kolom | Atribut dengan tipe data | `entity_id`, `qty_on_hand` |
| Baris / grain | Satu catatan sesuai detail tabel | Satu catatan stok |

`SET search_path TO bootcamp;` memilih schema yang dicari lebih dulu, jadi kita cukup menulis `stocks`, bukan `bootcamp.stocks`.

### Kelompok Perintah SQL

| Kelompok | Tujuan | Contoh |
|---|---|---|
| DDL | Mendefinisikan struktur | `CREATE`, `ALTER`, `DROP`, `TRUNCATE` |
| DML | Menambah atau mengubah isi | `INSERT`, `UPDATE`, `DELETE` |
| Query (sering disebut DQL) | Membaca data | `SELECT` |
| DCL | Mengatur akses | `GRANT`, `REVOKE` |
| TCL | Mengatur transaksi | `COMMIT`, `ROLLBACK` |

Fokus kelas: DDL dan `SELECT`.

---

## 02 — Struktur & Relasi Tabel

### Peta Tabel Master dan Referensi

| Area | Tabel |
|---|---|
| Wilayah & fasilitas | `locations`, `entity_types`, `entities` |
| Pengguna & kegiatan | `users`, `activities`, `entity_activities` |
| Material | `material_types`, `material_units`, `materials`, `batches` |
| Referensi pesanan | `order_types`, `order_statuses`, `delivery_types` |
| Referensi mutasi | `transaction_types`, `transaction_reasons` |

### Grain Tabel Operasional

| Tabel | Makna satu baris | Hal yang diperhatikan |
|---|---|---|
| `stocks` | Satu catatan stok per kombinasi dimensi | entity, activity, material, batch |
| `orders` | Satu dokumen permintaan / pengiriman | customer dan vendor adalah `entities` |
| `order_items` | Satu baris material dalam pesanan | PK `id`, pasangan order-material bisa berulang |
| `transactions` | Satu catatan mutasi stok | `opening_qty + change_qty = closing_qty` |

Snapshot `qty_on_hand` dan akumulasi `change_qty` menjawab pertanyaan yang berbeda.

### Relasi pada Schema `bootcamp`

| Induk | Anak / kolom referensi | Makna |
|---|---|---|
| `entities.id` | `orders.customer_id` | Fasilitas yang meminta |
| `entities.id` | `orders.vendor_id` | Fasilitas yang mengirim |
| `orders.id` | `order_items.order_id` | Pesanan memiliki 0..N baris item |
| `materials.id` | `stocks.material_id` | Material memiliki 0..N catatan stok |
| `stocks.id` | `transactions.stock_id` | Stok memiliki 0..N catatan mutasi |
| `entities` dan `activities` | Melalui `entity_activities` | Relasi N:M |

### Tipe Data

| Tipe PostgreSQL | Contoh kolom | Kegunaan |
|---|---|---|
| `SMALLINT` / `INT` | `status`, `entity_id` | Bilangan bulat dengan rentang berbeda |
| `BIGINT` | `qty_on_hand`, `change_qty` | Bilangan bulat untuk kuantitas / ID |
| `TEXT` | `name`, `no_document` | Teks dengan panjang bervariasi |
| `NUMERIC(p,s)` | `lat NUMERIC(10,6)` | Desimal dengan presisi tetap |
| `DATE` / `TIMESTAMP` | `expired_date`, `created_at` | Tanggal / tanggal dan waktu |
| `UUID` | `transactions.uuid` | Identifier berformat UUID |

### Primary Key dan Foreign Key

| Aspek | Primary key | Foreign key |
|---|---|---|
| Fungsi | Identitas unik baris | Referensi ke baris induk |
| Duplikasi | Nilai PK tidak boleh berulang | FK boleh berulang |
| NULL | Tidak boleh | Boleh jika tidak ada `NOT NULL` |
| Contoh | `orders.id` | `orders.customer_id` |

### Constraint dan Nilai Default

| Aturan | Contoh asli | Makna |
|---|---|---|
| `PRIMARY KEY` | `transactions.id` | Identitas unik dan tidak NULL |
| `FOREIGN KEY` | `stocks.entity_id REFERENCES entities(id)` | Nilai non-NULL merujuk induk |
| `NOT NULL` | `materials.name` | Nilai wajib tersedia |
| `UNIQUE` | `entities.code` | Kode unik |
| `UNIQUE` gabungan | `entity_activities(entity_id, activity_id)` | Pasangan fasilitas-kegiatan unik |
| `DEFAULT` | `stocks.qty_on_hand DEFAULT 0` | Nilai awal jika kolom tidak diberikan |

### DDL: Schema, Tabel, dan INSERT

```sql
CREATE SCHEMA bootcamp;
SET search_path TO bootcamp;

CREATE TABLE entity_types (
  id SMALLINT PRIMARY KEY,
  name TEXT NOT NULL,
  code TEXT NOT NULL
);

INSERT INTO transaction_types (id, name, direction)
VALUES
  (1, 'Penerimaan', 1),
  (2, 'Pengeluaran', -1);
```

Isi tabel induk sebelum tabel anak: `transaction_reasons` memerlukan `transaction_type_id` yang sudah ada. DDL lengkapnya ada di [`postgres/ddl/postgres.sql`](./postgres/ddl/postgres.sql).

| Perintah | Efek | Contoh |
|---|---|---|
| `ALTER TABLE` | Mengubah struktur / aturan | `ALTER TABLE ... ADD CONSTRAINT ...` |
| `DROP TABLE` | Menghapus tabel beserta isinya | `DROP TABLE tabel_demo;` |
| `TRUNCATE TABLE` | Mengosongkan seluruh tabel | `TRUNCATE TABLE tabel_demo;` |
| `DELETE FROM` | Menghapus baris sesuai filter | `DELETE FROM tabel_demo WHERE id = 1;` |

---

## Data Mini

Semua contoh query di slide dan di README ini memakai data mini berikut ([`postgres/data_mini/`](./postgres/data_mini/)).

**entities** (kolom terpilih) dan **materials** (kolom terpilih):

| id | name | entity_type_id | | id | name | unit |
|---|---|---|---|---|---|---|
| 1 | Dinkes Prov | 1 | | 1000 | Vaksin A | dosis |
| 2 | Dinkes Kab | 2 | | 1001 | Syringe | pcs |
| 3 | PKM Melati | 3 | | 1002 | Safety box | box |
| 4 | PKM Mawar | 3 | | | | |

**stocks** (semua memakai `activity_id = 1`):

| id | entity_id | material_id | batch_id | qty_on_hand |
|---|---|---|---|---|
| 100 | 2 | 1000 | 5000 | 800 |
| 101 | 3 | 1000 | 5000 | 120 |
| 102 | 3 | 1000 | 5001 | 80 |
| 103 | 4 | 1000 | 5001 | 0 |
| 104 | 3 | 1001 | 5002 | 500 |

**orders** (status: 1 Draft, 2 Dikirim, 3 Diterima):

| id | customer_id | vendor_id | order_status_id | created_at | deleted_at |
|---|---|---|---|---|---|
| 201 | 3 | 2 | 3 | 2026-02-01 | NULL |
| 202 | 4 | 2 | 2 | 2026-02-10 | NULL |
| 203 | 3 | 2 | 1 | 2026-02-15 | NULL |
| 204 | 3 | 2 | 3 | 2026-01-20 | NULL |
| 205 | 4 | 2 | 1 | 2026-02-18 | 2026-02-20 |

**order_items**:

| id | order_id | material_id | qty_requested | qty_approved | qty_sent |
|---|---|---|---|---|---|
| 301 | 201 | 1000 | 200 | 180 | 180 |
| 302 | 201 | 1001 | 100 | 100 | 100 |
| 303 | 202 | 1000 | 150 | 150 | 150 |
| 304 | 203 | 1000 | 100 | NULL | NULL |
| 305 | 204 | 1000 | 50 | 50 | 50 |
| 306 | 205 | 1000 | 70 | NULL | NULL |

**transactions** (mutasi material 1000):

| id | stock_id | opening_qty | change_qty | closing_qty |
|---|---|---|---|---|
| 9001 | 101 | 0 | 180 | 180 |
| 9002 | 101 | 180 | -60 | 120 |
| 9003 | 102 | 0 | 100 | 100 |
| 9004 | 102 | 100 | -20 | 80 |
| 9005 | 103 | 0 | 150 | 150 |
| 9006 | 103 | 150 | -150 | 0 |

---

## 03 — Membaca Data dengan SELECT

```sql
-- Choose columns
SELECT id, name
FROM entities
ORDER BY id;

-- Alias and calculated column: 9001 -> 180, 9002 -> 120
SELECT id,
       opening_qty + change_qty AS expected
FROM transactions
WHERE id IN (9001, 9002)
ORDER BY id;

-- WHERE: only rows whose condition is TRUE pass (101 -> 120, 102 -> 80)
SELECT id, qty_on_hand
FROM stocks
WHERE entity_id = 3
  AND material_id = 1000
  AND activity_id = 1
  AND qty_on_hand > 0
ORDER BY id;
```

| Konsep | Contoh | Catatan |
|---|---|---|
| `AND`, `OR`, `NOT` | `WHERE deleted_at IS NULL AND (customer_id = 3 OR customer_id = 4) AND NOT (order_status_id = 1)` | Prioritas: `NOT`, `AND`, `OR`. Pakai tanda kurung supaya jelas. |
| `IN` | `WHERE entity_id IN (3, 4)` | Meringkas beberapa `OR` |
| `BETWEEN` | `WHERE qty_on_hand BETWEEN 1 AND 200` | Batas bawah dan atas ikut masuk |
| `LIKE` / `ILIKE` | `WHERE name LIKE 'PKM%'` | `%` nol atau lebih karakter, `_` satu karakter. `ILIKE` tidak membedakan huruf besar-kecil. |
| `IS NULL` / `COALESCE` | `COALESCE(qty_approved, 0)` | `= NULL` tidak pernah TRUE; pakai `IS NULL`. |
| Rentang tanggal | `created_at >= TIMESTAMP '2026-02-01' AND created_at < TIMESTAMP '2026-03-01'` | Mengambil seluruh Februari tanpa menebak jam terakhir |
| `DISTINCT` | `SELECT DISTINCT entity_id FROM stocks` | Mengambil kombinasi nilai unik |
| `ORDER BY` / `LIMIT` | `ORDER BY qty_on_hand DESC, id ASC LIMIT 2` | Tanpa `ORDER BY`, urutan hasil tidak dijamin |

---

## 04 — Agregasi & JOIN

### Agregasi, GROUP BY, dan HAVING

```sql
-- One material and activity: rows 4, total 1000, min 0, max 800, avg 250
SELECT COUNT(*) AS rows,
       SUM(qty_on_hand) AS total,
       MIN(qty_on_hand) AS min_qty,
       MAX(qty_on_hand) AS max_qty,
       AVG(qty_on_hand) AS avg_qty
FROM stocks
WHERE material_id = 1000
  AND activity_id = 1;

-- Balance per facility, only groups with at least 200 doses: 2 -> 800, 3 -> 200
SELECT entity_id,
       SUM(qty_on_hand) AS total
FROM stocks
WHERE material_id = 1000
  AND activity_id = 1
GROUP BY entity_id
HAVING SUM(qty_on_hand) >= 200
ORDER BY entity_id;
```

- `COUNT(*)` menghitung semua baris; `COUNT(kolom)` mengabaikan NULL; `COUNT(DISTINCT kolom)` menghitung nilai unik.
- Aturan aman: kolom di `SELECT` yang tidak diagregasi ikut `GROUP BY`.
- `WHERE` bekerja pada baris, `HAVING` bekerja pada hasil kelompok.

**Urutan logis query:** `FROM`/`JOIN` → `WHERE` → `GROUP BY` → `HAVING` → `SELECT` (lalu `DISTINCT`) → `ORDER BY` → `LIMIT`.

### CASE WHEN

```sql
SELECT id,
       CASE
         WHEN qty_on_hand = 0 THEN 'Kosong'
         WHEN qty_on_hand < 100 THEN 'Rendah'
         ELSE 'Tersedia'
       END AS label
FROM stocks
WHERE material_id = 1000
  AND activity_id = 1
ORDER BY id;
```

### JOIN

| Bentuk JOIN | Baris yang dipertahankan | Contoh |
|---|---|---|
| `INNER JOIN` | Hanya pasangan yang cocok | Stok dengan nama material |
| `LEFT JOIN` | Semua baris kiri | Semua fasilitas, termasuk tanpa order |
| `RIGHT JOIN` | Semua baris kanan | Dapat ditulis ulang dengan `LEFT JOIN` |
| `CROSS JOIN` | Semua kombinasi | Fasilitas × kegiatan |
| Self join | Tabel yang sama memakai alias berbeda | Fasilitas dan induknya |

```sql
-- Two roles of entities in one order: 201 -> PKM Melati (customer), Dinkes Kab (vendor)
SELECT o.id,
       c.name AS customer,
       v.name AS vendor
FROM orders AS o
JOIN entities AS c ON c.id = o.customer_id
JOIN entities AS v ON v.id = o.vendor_id
WHERE o.id = 201;

-- LEFT JOIN + COUNT(o.id) keeps facilities with zero orders
SELECT e.name, COUNT(o.id) AS total
FROM entities AS e
LEFT JOIN orders AS o
  ON o.customer_id = e.id
 AND o.deleted_at IS NULL
GROUP BY e.id, e.name
ORDER BY e.id;
```

**Risiko JOIN:** satu order bisa jadi banyak baris. Empat order nondeleted menghasilkan lima baris setelah JOIN ke `order_items`, karena order 201 punya dua item. `COUNT(*)` setelah JOIN menghitung baris JOIN, bukan jumlah order.

**UNION vs UNION ALL:** `UNION ALL` menumpuk baris dan mempertahankan duplikasi; `UNION` menghapus duplikasi. JOIN mencocokkan baris dari sumber berbeda, UNION menumpuk baris hasil query.

---

## 05 — Subquery & CTE

| Bentuk | Lokasi umum | Contoh tujuan |
|---|---|---|
| Scalar | `SELECT` atau pembanding `WHERE` | Stok di atas rata-rata |
| Daftar / set | `IN` / `NOT IN` | Fasilitas yang memiliki stok |
| Derived table | `FROM` | Filter saldo hasil agregasi |
| Correlated | Merujuk kolom query luar | Material tanpa stok |

```sql
-- Scalar subquery: stock above the average (250) -> id 100
SELECT id, qty_on_hand
FROM stocks
WHERE material_id = 1000 AND activity_id = 1
  AND qty_on_hand > (
    SELECT AVG(qty_on_hand)
    FROM stocks
    WHERE material_id = 1000
      AND activity_id = 1
  )
ORDER BY id;

-- NOT EXISTS: material without any stock row -> 1002 Safety box
SELECT m.id, m.name
FROM materials AS m
WHERE NOT EXISTS (
  SELECT 1 FROM stocks AS s
  WHERE s.material_id = m.id
)
ORDER BY m.id;

-- CTE: name a step, then read from it
WITH stock_summary AS (
  SELECT entity_id, SUM(qty_on_hand) AS total
  FROM stocks
  WHERE material_id = 1000 AND activity_id = 1
  GROUP BY entity_id
)
SELECT entity_id, total
FROM stock_summary
WHERE total >= 200
ORDER BY entity_id;
```

CTE membantu keterbacaan. CTE berlaku hanya dalam satu statement, bukan tabel permanen, dan tidak otomatis lebih cepat.

| Pilihan | Paling membantu ketika… | Hal yang diperiksa |
|---|---|---|
| JOIN | Perlu kolom dari beberapa sumber | Kardinalitas dan duplikasi |
| `IN` / `EXISTS` | Perlu memeriksa keanggotaan / keberadaan | NULL dan korelasi |
| Derived table | Hasil query langsung menjadi sumber | Alias dan grain hasil |
| CTE | Query memiliki beberapa tahap yang bernama | Scope dan rencana eksekusi |

### Kesalahan Umum

| Gejala | Kemungkinan penyebab | Pemeriksaan |
|---|---|---|
| Unknown column | Memakai kolom dari contoh lama | Gunakan `qty_on_hand`, `qty_sent`, `created_at` |
| Hasil nol terlalu besar | `COUNT(*)` setelah `LEFT JOIN` | Gunakan `COUNT(o.id)` |
| Jumlah membesar | JOIN stok ke mutasi atau order ke item | Grain dan kardinalitas |
| Status keliru | Menebak arti ID numerik | JOIN ke tabel referensi |
| Jumlah campur unit | Menjumlah dosis dan pcs | Filter material / unit yang sebanding |
| Pesanan terhapus ikut laporan | Soft delete belum difilter | `deleted_at IS NULL` |

---

## 06 — SQL Integration dengan Python

Python ngobrol dengan database: **kode Python** menulis query → **driver** (`psycopg2`) menerjemahkan → **PostgreSQL** menjalankan query → hasilnya jadi **DataFrame** pandas.

SQL mengambil dan meringkas data di database, Python mengolah lanjutan, lalu hasilnya disimpan lagi ke database. Contoh lengkapnya ada di [`sql_integration.py`](./sql_integration.py):

```bash
python sql_integration.py
```

```text
Koneksi berhasil!

Saldo material 1000 per entity_id:
   entity_id  total
0          2    800
1          3    200
2          4      0
...
Isi tabel bootcamp.stock_summary:
   entity_id  total     label
0          2    800  Tersedia
1          3    200  Tersedia
2          4      0    Kosong
```

| Langkah | Kode | Artinya |
|---|---|---|
| 1. Koneksi | `create_engine("postgresql+psycopg2://peserta:rahasia@localhost:5432/bootcamp_db")` | Jenis database + driver, user:password, host:port, nama database |
| 2. Baca | `pd.read_sql(query, engine)` | Kirim query, hasilnya langsung jadi DataFrame |
| 3. Parameter | `pd.read_sql(text("... WHERE entity_id = :entity_id"), engine, params={"entity_id": 3})` | Nilai dari luar dikirim lewat `params`, bukan ditempel ke teks query |
| 4. Simpan | `df.to_sql("stock_summary", engine, schema="bootcamp", if_exists="replace", index=False)` | Simpan DataFrame jadi tabel baru |

- **Jangan tempel nilai ke query** dengan f-string. Kalau nilainya berasal dari input orang lain, query bisa disusupi perintah SQL jahat (SQL injection).
- **Pilihan `if_exists`:** `fail` (error kalau tabel sudah ada, default), `replace` (hapus lalu buat ulang), `append` (tambah baris).
- **Password jangan ditulis langsung** di kode sungguhan. `sql_integration.py` membaca alamat database dari environment variable `DATABASE_URL`, dengan nilai default yang sama dengan `docker-compose.yml`.

**Mini ETL pakai SQL + Python:** Extract dengan `pd.read_sql()` → Transform dengan pandas → Load dengan `df.to_sql()`.

- Kerja berat seperti filter, JOIN, dan SUM lebih baik di SQL. Database lebih cepat untuk data besar.
- Logika yang ribet, misalnya format teks atau aturan khusus, lebih nyaman di Python.
- Ambil kolom yang dipakai saja. Hindari `SELECT *` dari tabel berisi jutaan baris.

---

## Latihan

Soal latihan 1–7 ada di [`postgres/exercises/latihan.sql`](./postgres/exercises/latihan.sql). Kunci jawaban latihan 1–6 ada di [`postgres/exercises/kunci-jawaban.sql`](./postgres/exercises/kunci-jawaban.sql), lengkap dengan hasil yang diharapkan pada data mini. Latihan 7 dikerjakan di Python; contoh jawabannya adalah [`sql_integration.py`](./sql_integration.py).

| Latihan | Topik | Waktu |
|---|---|---|
| 1 | Kenalan dengan database (DBeaver) | 10 menit |
| 2 | Struktur dan relasi tabel | 15 menit |
| 3 | SELECT dan filter | 10 menit |
| 4 | GROUP BY dan HAVING | 10–15 menit |
| 5 | JOIN | 15 menit |
| 6 | Laporan stok dan distribusi | 20 menit |
| 7 | SQL integration dengan Python | 15 menit |

### Peta Singkat Menyusun Query

| Pertanyaan | Konsep / klausa |
|---|---|
| Satu baris hasil mewakili apa? | Grain, key, dan satuan |
| Data berasal dari tabel mana? | `FROM` dan `JOIN` |
| Baris mana yang dihitung? | `WHERE` dan soft delete |
| Ringkasan per apa? | `GROUP BY` dan agregat |
| Kelompok mana yang tampil? | `HAVING` |
| Bagaimana bentuk keluaran? | `SELECT`, `ORDER BY`, `LIMIT` |
| Perlu beberapa tahap? | Subquery atau CTE |

## Selesai Praktik

```bash
docker compose down      # stop the database, keep the data
docker compose down -v   # stop and delete all data
```
