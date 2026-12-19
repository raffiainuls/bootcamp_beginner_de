# Pertemuan 6 — Data Pipeline Automation (ELT + dbt + Dagster)

## Slide presentasi

- Bootcamp Data Engineering Nusacodes day6 (Google Slides, dibagikan oleh mentor)

## Tujuan

Hari ini kita membangun satu pipeline utuh, dari database aplikasi sampai laporan yang berjalan otomatis:

```text
PostgreSQL (OLTP)          ClickHouse (OLAP)
supply_app.*  ── Extract ──> Python ── Load ──> raw.*  ── dbt ──> staging.stg_*  ── dbt ──> marts.mart_*
                                                    ▲
                                Dagster: menjalankan semua langkah sesuai urutan dan jadwal
```

| Langkah | Alat | Hasil |
|---|---|---|
| **E**xtract | Python + psycopg2 | membaca tabel dari PostgreSQL |
| **L**oad | Python + clickhouse-connect | menyalin tabel apa adanya ke database `raw` di ClickHouse |
| **T**ransform | dbt | `staging` (rapi per tabel) lalu `marts` (siap dipakai laporan) |
| Automation | Dagster | urutan langkah, log setiap run, dan jadwal otomatis |

Setelah pertemuan ini peserta dapat:

1. Menjelaskan kenapa data dipindah dari OLTP ke OLAP, dan kenapa polanya ELT.
2. Menjalankan Extract & Load dengan Python tanpa membuat data dobel saat dijalankan ulang.
3. Membuat model dbt staging dan mart, lalu mengujinya dengan `dbt build`.
4. Menjalankan seluruh pipeline dari UI Dagster dan membaca lineage-nya.
5. Menyalakan schedule supaya pipeline berjalan sendiri.

## Data yang dipakai

Source adalah database aplikasi distribusi barang ke fasilitas kesehatan. Schema `supply_app` di PostgreSQL berisi:

| Tabel | Isi | Kolom penting |
|---|---|---|
| `facilities` | daftar fasilitas (gudang, puskesmas, supplier) | `facility_id`, `facility_name`, `facility_type_id`, `is_supplier` |
| `products` | daftar produk | `product_id`, `product_name`, `is_cold_chain` |
| `inventory` | stok produk di tiap fasilitas | `inventory_id`, `facility_id`, `product_id`, `qty_available` |
| `requests` | permintaan barang antar fasilitas | `request_id`, `requester_id`, `supplier_id`, `created_at`, `shipped_at`, `deleted_at` |
| `request_lines` | rincian produk di tiap permintaan (dipakai di tugas) | `line_id`, `request_id`, `product_id`, `qty_requested`, `qty_shipped` |

Nama tabel yang sama dipakai di setiap tahap:

| Source (PostgreSQL) | Raw (ClickHouse) | Staging (dbt view) | Mart (dbt table) |
|---|---|---|---|
| `supply_app.facilities` | `raw.facilities` | `staging.stg_facilities` | `marts.mart_inventory_by_facility` |
| `supply_app.products` | `raw.products` | `staging.stg_products` | `marts.mart_inventory_by_facility` |
| `supply_app.inventory` | `raw.inventory` | `staging.stg_inventory` | `marts.mart_inventory_by_facility` |
| `supply_app.requests` | `raw.requests` | `staging.stg_requests` | `marts.mart_daily_requests` |

## Struktur folder

```text
pertemuan-6/
├── README.md
├── docker-compose.yml          PostgreSQL (port 5433) + ClickHouse (port 8123)
├── .env.example                contoh koneksi, disalin menjadi .env
├── requirements.txt
├── source/
│   ├── data/*.csv              data latihan
│   ├── schema.sql              DDL tabel supply_app di PostgreSQL
│   └── load_source.py          mengisi PostgreSQL dari CSV
├── extract_load/
│   ├── extract_load.py         Extract dari PostgreSQL, Load ke ClickHouse
│   └── schema/*.sql            DDL tabel raw di ClickHouse
├── dbt_project/
│   ├── dbt_project.yml
│   ├── profiles.yml            koneksi dbt ke ClickHouse
│   ├── macros/generate_schema_name.sql
│   └── models/
│       ├── sources.yml         tabel raw yang dibaca dbt
│       ├── staging/            stg_*.sql + test
│       └── marts/              mart_*.sql + test
└── orchestration/
    └── definitions.py          asset, job, dan schedule Dagster
```

## Prasyarat

- Python 3.10–3.12
- Docker Desktop (atau OrbStack) dalam keadaan menyala
- Port `5433`, `8123`, dan `3000` belum dipakai aplikasi lain

Semua perintah di bawah dijalankan dari folder `pertemuan-6`:

```bash
cd bootcamp_beginner_de/pertemuan-6
```

## Langkah 0 — Siapkan environment Python

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
cp .env.example .env               # Windows: copy .env.example .env
```

Cek instalasi:

```bash
dbt --version
dagster --version
```

> Selalu aktifkan `.venv` sebelum menjalankan perintah di bawah. Kalau tidak aktif, perintah `dbt` dan `dagster` tidak ditemukan.

## Langkah 1 — Nyalakan database

```bash
docker compose up -d
docker compose ps
```

Tunggu sampai kedua container berstatus `healthy`.

## Langkah 2 — Isi database source (OLTP)

```bash
python source/load_source.py
```

Output yang diharapkan:

```text
supply_app.facilities: 142 rows
supply_app.products: 38 rows
supply_app.inventory: 1917 rows
supply_app.requests: 2020 rows
supply_app.request_lines: 4565 rows
Source database is ready.
```

Lihat datanya langsung di PostgreSQL:

```bash
docker compose exec postgres psql -U postgresdev -d supply_db \
  -c "SELECT request_id, request_number, requester_id, created_at FROM supply_app.requests LIMIT 5;"
```

Langkah ini hanya disiapkan sekali. Di dunia nyata, tabel ini diisi oleh aplikasi, bukan oleh kita.

## Langkah 3 — Extract & Load dengan Python

Buka [`extract_load/extract_load.py`](./extract_load/extract_load.py). Isinya ada tiga bagian:

1. `extract(table)`: `SELECT * FROM supply_app.<table>` lalu hasilnya disimpan ke DataFrame.
2. `load(table, df)`: buat database `raw` dan tabelnya kalau belum ada, kosongkan dengan `TRUNCATE`, lalu masukkan DataFrame.
3. `TABLES`: daftar tabel yang diproses.

Jalankan semua tabel:

```bash
python extract_load/extract_load.py
```

Atau satu tabel saja:

```bash
python extract_load/extract_load.py requests
```

Cek hasilnya di ClickHouse:

```bash
docker compose exec clickhouse clickhouse-client -u clickhousedev --password adminpass123 \
  -q "SELECT count() FROM raw.requests"
```

Jalankan `extract_load.py` sekali lagi, lalu hitung ulang. Jumlahnya tetap `2020` karena tabel dikosongkan dulu sebelum diisi (full refresh). Inilah yang dimaksud pipeline yang aman dijalankan ulang (idempotent).

## Langkah 4 — Transform dengan dbt

Model dbt dibagi dua lapis:

| Lapis | Folder | Bentuk di ClickHouse | Tugasnya |
|---|---|---|---|
| staging | `models/staging/` | view di database `staging` | rapikan satu tabel raw: pilih kolom, ubah tipe, buang baris terhapus |
| marts | `models/marts/` | table di database `marts` | gabungkan dan hitung untuk laporan |

Dua fungsi yang wajib dipahami:

- `{{ source('raw', 'requests') }}` membaca tabel hasil Load (`raw.requests`). Daftarnya ada di `models/sources.yml`.
- `{{ ref('stg_requests') }}` membaca model dbt lain. Dari `ref()` inilah dbt tahu urutan: `stg_requests` dibuat dulu, baru `mart_daily_requests`.

Contoh model mart, [`models/marts/mart_daily_requests.sql`](./dbt_project/models/marts/mart_daily_requests.sql):

```sql
SELECT
    request_date,
    count() AS total_requests,
    sum(total_lines) AS total_lines,
    uniqExact(requester_id) AS unique_requesters,
    countIf(shipped_at IS NOT NULL) AS shipped_requests
FROM {{ ref('stg_requests') }}
GROUP BY request_date
ORDER BY request_date
```

Jalankan dbt secara manual:

```bash
cd dbt_project
dbt debug --profiles-dir .     # cek koneksi, harus "All checks passed!"
dbt build --profiles-dir .     # run model + test sesuai urutan
cd ..
```

`dbt build` = `dbt run` + `dbt test` dalam urutan yang benar. Hasil yang diharapkan: `Done. PASS=27 WARN=0 ERROR=0`.

Cek mart:

```bash
docker compose exec clickhouse clickhouse-client -u clickhousedev --password adminpass123 \
  -q "SELECT * FROM marts.mart_daily_requests ORDER BY request_date DESC LIMIT 5"
```

## Langkah 5 — Jalankan pipeline dari Dagster

Sampai di sini kita masih menjalankan tiap langkah dengan tangan. Dagster mengambil alih: menjalankan Extract & Load, lalu dbt, sesuai urutan, mencatat log, dan menjadwalkannya.

Buka [`orchestration/definitions.py`](./orchestration/definitions.py). Isinya tiga bagian:

1. **Asset raw**: satu asset per tabel (`raw/facilities`, `raw/products`, `raw/inventory`, `raw/requests`). Setiap asset memanggil `extract_load.run(table)`.
2. **Asset dbt**: setiap model dbt otomatis menjadi asset (`staging/stg_*`, `marts/mart_*`). Saat dijalankan, Dagster memanggil `dbt build`.
3. **Job dan schedule**: `elt_job` menjalankan semua asset, dan `elt_job_schedule` menjalankan job itu setiap 5 menit.

Nyalakan Dagster:

```bash
dagster dev -f orchestration/definitions.py
```

Buka [http://localhost:3000](http://localhost:3000), lalu:

1. Buka menu **Assets** → **View lineage**. Lihat alurnya: `raw/requests → staging/stg_requests → marts/mart_daily_requests`.
2. Klik **Materialize all**.
3. Buka menu **Runs**, lalu buka run yang paling baru. Di log terlihat `[extract]`, `[load]`, dan output `dbt build`.
4. Run sukses kalau statusnya **Success** dan semua asset berwarna hijau.

## Langkah 6 — Automation: nyalakan schedule

1. Buka menu **Automation** (di versi lama: **Schedules**).
2. Klik `elt_job_schedule`, lalu nyalakan toggle-nya.
3. Tunggu sampai menit kelipatan 5 berikutnya (misalnya 10.05, 10.10). Run baru akan muncul di **Runs** dengan tag `elt_job_schedule`.

Jadwal ditulis dalam format cron di `definitions.py`:

```python
cron_schedule="*/5 * * * *",          # every 5 minutes
execution_timezone="Asia/Jakarta",
```

| Cron | Artinya |
|---|---|
| `*/5 * * * *` | setiap 5 menit |
| `0 * * * *` | setiap jam, menit ke-0 |
| `0 6 * * *` | setiap hari pukul 06.00 |
| `0 6 * * 1` | setiap Senin pukul 06.00 |

Setiap kali `definitions.py` diubah, klik **Reload definitions** di halaman **Deployment** atau jalankan ulang `dagster dev`.

> Tanpa `DAGSTER_HOME`, `dagster dev` menyimpan riwayat run dan status schedule di folder sementara. Akibatnya, setelah `dagster dev` dimatikan, schedule perlu dinyalakan lagi. Supaya tersimpan, jalankan dulu:
>
> ```bash
> export DAGSTER_HOME="$(pwd)/.dagster_home" && mkdir -p "$DAGSTER_HOME"
> # Windows PowerShell: $env:DAGSTER_HOME="$PWD\.dagster_home"; mkdir $env:DAGSTER_HOME
> ```

## Cek hasil akhir

```bash
docker compose exec clickhouse clickhouse-client -u clickhousedev --password adminpass123 -q "
SELECT 'raw.requests' AS table_name, count() AS total_rows FROM raw.requests
UNION ALL SELECT 'staging.stg_requests', count() FROM staging.stg_requests
UNION ALL SELECT 'marts.mart_daily_requests', count() FROM marts.mart_daily_requests
UNION ALL SELECT 'marts.mart_inventory_by_facility', count() FROM marts.mart_inventory_by_facility"
```

Semua angka harus lebih besar dari nol.

## Selesai praktik

1. Matikan Dagster dengan `Ctrl+C` di terminal tempat `dagster dev` berjalan.
2. Matikan database:

```bash
docker compose down        # data tetap tersimpan
docker compose down -v     # data ikut dihapus (mulai dari nol lagi)
```

## Troubleshooting

| Gejala | Penyebab dan solusi |
|---|---|
| `dbt: command not found` atau Dagster error `dbt executable ... not found` | `.venv` belum aktif. Jalankan `source .venv/bin/activate`, lalu ulangi. |
| `port is already allocated` saat `docker compose up` | Port 5433 atau 8123 dipakai container lain. Cek dengan `docker ps`, lalu matikan container latihan lama. |
| `connection refused` ke PostgreSQL atau ClickHouse | Database belum `healthy`. Cek dengan `docker compose ps`. |
| `Table raw.requests does not exist` saat `dbt build` | Extract & Load belum dijalankan. Jalankan Langkah 3 atau materialize asset `raw/*`. |
| Asset dbt tidak muncul di Dagster | Error di file dbt. Jalankan `dbt build --profiles-dir .` di folder `dbt_project` untuk melihat pesan error-nya. |
| Schedule tidak memicu run | Toggle schedule belum menyala, atau `dagster dev` sudah dimatikan. |

## Tugas

Tambahkan tabel `request_lines` ke pipeline, dari ujung ke ujung:

1. **Extract & Load**: tambahkan `"request_lines"` ke `TABLES` di `extract_load.py`, lalu buat `extract_load/schema/request_lines.sql`. Kolom `qty_approved` dan `qty_shipped` boleh kosong, jadi gunakan `Nullable(Int64)`.
2. **Source dbt**: tambahkan `request_lines` ke `models/sources.yml`, lengkap dengan test `unique` dan `not_null` untuk `line_id`.
3. **Staging**: buat `models/staging/stg_request_lines.sql`.
4. **Mart**: buat `models/marts/mart_product_demand.sql` berisi total `qty_requested` dan total `qty_shipped` per produk per bulan. Gabungkan dengan `stg_products` untuk menampilkan `product_name`.
5. **Test**: tambahkan minimal satu test untuk mart baru.
6. **Automation**: ubah schedule menjadi setiap jam (`0 * * * *`), reload Dagster, lalu nyalakan schedule-nya.

Yang dikumpulkan:

- Screenshot lineage Dagster yang memperlihatkan `raw/request_lines → staging/stg_request_lines → marts/mart_product_demand`.
- Screenshot run sukses di Dagster.
- Screenshot hasil `SELECT * FROM marts.mart_product_demand LIMIT 10`.
- Screenshot schedule yang aktif dengan cron `0 * * * *`.
