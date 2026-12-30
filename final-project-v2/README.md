# TransJakarta Service Analytics — Final Project v2

Contoh final project kedua. Sumber datanya adalah feed jadwal resmi TransJakarta (format GTFS) yang diunduh lewat HTTP, bukan CSV statis seperti [final project v1 (YouTube Trending)](../final-project/README.md).

Pipeline ELT ini:

1. mengunduh feed GTFS dan mengecek apakah versinya baru,
2. memuatnya ke ClickHouse bronze,
3. mentransformasi dengan dbt ke silver dan gold,
4. diorkestrasi oleh Dagster,
5. disajikan lewat FastAPI dan web dashboard.

Yang membedakan v2 dari v1:

- **Dimulai dari kebutuhan analyst.** Pertanyaan bisnis ditulis dulu, baru tabel dan pipeline-nya dirancang. Lihat [docs/analisis-kebutuhan.md](./docs/analisis-kebutuhan.md).
- **Load berbasis perubahan.** Pipeline hanya memuat ulang kalau isi feed berubah (dicek dengan hash), dan setiap versi disimpan sebagai snapshot.
- **Data relasional.** Satu feed berisi banyak tabel yang saling terhubung (rute, trip, halte, jadwal, tarif), jadi join dan test relasi menjadi inti latihan.

## Pertanyaan yang dijawab

| No | Pertanyaan bisnis | Tabel gold |
|---|---|---|
| 1 | Berapa rute, halte, dan keberangkatan per jenis layanan? | `mart_service_type_summary` |
| 2 | Rute mana yang paling sering dan paling jarang lewat, per jam dan per tipe hari? | `mart_route_summary`, `mart_route_hourly_frequency` |
| 3 | Kapan rute mulai dan selesai beroperasi, mana yang jalan malam? | `mart_route_summary` |
| 4 | Halte mana yang menjadi simpul? | `mart_stop_connectivity` |
| 5 | Berapa panjang rute, waktu tempuh, dan kecepatan terjadwalnya? | `mart_route_summary` |
| 6 | Bagaimana tarif per jenis layanan dan berapa rute yang gratis? | `mart_service_type_summary`, `mart_route_summary` |
| 7 | Apa yang berubah antar versi feed? | `mart_feed_changes` |

Penjelasan lengkap (pengguna, definisi metrik, grain, freshness, strategi load, aturan kualitas data) ada di [docs/analisis-kebutuhan.md](./docs/analisis-kebutuhan.md). **Baca dokumen ini dulu sebelum membaca kodenya.**

## Arsitektur

```mermaid
flowchart LR
    A[GTFS zip<br/>gtfs.transjakarta.co.id] --> B[Python loader<br/>hash + cek versi]
    B -->|versi baru| C[(ClickHouse Bronze<br/>raw_* / String)]
    B -->|versi sama| X[Berhenti]
    C -->|dbt cleaning & typing| D[(ClickHouse Silver<br/>stg_*)]
    D -->|dbt aggregation| E[(ClickHouse Gold<br/>mart_*)]
    E --> F[FastAPI]
    F --> G[Web dashboard]
    H[Dagster] -. orchestrate & validate .-> B
    H -.-> D
    H -.-> E
```

## Teknologi

- ClickHouse 24.8 sebagai data warehouse.
- Python (`urllib`, `zipfile`, `hashlib`, `clickhouse-connect`) untuk extract dan load.
- dbt Core dan `dbt-clickhouse` untuk transformasi silver dan gold.
- Dagster untuk orchestration, retry, validasi, dan schedule.
- FastAPI untuk API analitik.
- HTML, CSS, JavaScript, Chart.js, dan Leaflet (peta OpenStreetMap) untuk dashboard.
- Docker Compose untuk menjalankan semua service.

## Struktur project

| Path | Kegunaan |
|---|---|
| `docs/analisis-kebutuhan.md` | Analisis kebutuhan analyst (12 poin) sebelum membangun pipeline |
| `ingestion/load_gtfs.py` | Unduh feed, hitung hash, muat semua file ke `bronze.raw_*` |
| `data/feeds/` | Landing zone: zip yang diunduh disimpan per versi (tidak di-commit) |
| `dbt/models/silver/` | 11 model `stg_*`: cleaning, typing, jam ke detik, halte induk, penjabaran keberangkatan |
| `dbt/models/gold/` | 5 model `mart_*` untuk analyst |
| `dbt/models/*/schema.yml` | Kamus data dan test bawaan dbt |
| `dbt/tests/` | Test SQL khusus (id unik, relasi per versi, koordinat, frekuensi, warning) |
| `dbt/macros/gtfs_helpers.sql` | Macro konversi jam GTFS dan filter versi terbaru |
| `orchestration/definitions.py` | Job, op, retry, validasi, dan schedule Dagster |
| `dashboard/` | FastAPI, halaman dashboard, dan Dockerfile |
| `docker-compose.yml` | ClickHouse, Dagster webserver/daemon, dashboard |
| `scripts/run_pipeline.sh` | Alternatif menjalankan pipeline dari host tanpa Dagster |

## Prasyarat

- Docker Desktop (atau OrbStack / Docker Engine) dengan Docker Compose v2.
- Port `28123`, `29000`, `23000`, dan `28080` kosong. Port ini sengaja berbeda dari v1 supaya kedua project bisa jalan bersamaan.
- Koneksi internet: untuk mengunduh feed, dan untuk Chart.js, Leaflet, font, serta tile peta di dashboard.

## Quick start

```bash
cd final-project-v2
docker compose up -d --build
docker compose ps
```

Tunggu sampai `transjakarta-clickhouse`, `transjakarta-dagster-webserver`, dan `transjakarta-dashboard` berstatus `healthy`.

Pada instalasi pertama, dashboard masih kosong sampai pipeline dijalankan.

### Menjalankan pipeline lewat Dagster

1. Buka `http://localhost:23000`.
2. Masuk ke **Jobs**, pilih `transjakarta_gtfs_elt_job`.
3. Klik **Launchpad**, lalu **Launch Run**.
4. Tunggu semua langkah hijau dan run berstatus **Succeeded**.
5. Buka `http://localhost:28080`.

Jalankan job yang sama sekali lagi. Kali ini `load_bronze` melihat versi feed sudah ada, mengeluarkan output `no_change`, dan langkah silver sampai validasi otomatis **dilewati** (skipped). Inilah load berbasis perubahan.

Untuk memaksa memuat ulang versi yang sama, isi config di Launchpad:

```yaml
ops:
  load_bronze:
    config:
      force: true
```

### Job dan schedule

| Nama | Isi |
|---|---|
| `transjakarta_gtfs_elt_job` | `load_bronze → build_silver → build_gold → run_data_tests → validate_warehouse` |
| `transjakarta_transform_only_job` | Membangun ulang silver dan gold dari bronze tanpa mengunduh. Pakai saat mengubah model dbt. |
| `daily_feed_check_schedule` | Menjalankan `transjakarta_gtfs_elt_job` setiap hari 05:00 WIB. Default mati; nyalakan di menu **Automation**. |

### URL service

| Service | URL |
|---|---|
| Dagster UI | `http://localhost:23000` |
| Dashboard | `http://localhost:28080` |
| Swagger API | `http://localhost:28080/docs` |
| API health | `http://localhost:28080/api/health` |
| ClickHouse HTTP | `http://localhost:28123` |

## Alternatif: menjalankan dari terminal

Di dalam container Dagster (dependency sudah tersedia):

```bash
# Download and load the feed (skips when the version is already loaded)
docker compose exec dagster-webserver python ingestion/load_gtfs.py
# Build silver and gold, then run every test
docker compose exec dagster-webserver dbt build --project-dir dbt --profiles-dir dbt
```

Opsi loader:

```bash
# Reload even if this feed version is already in bronze
docker compose exec dagster-webserver python ingestion/load_gtfs.py --force
# Load a zip file from disk instead of downloading
docker compose exec dagster-webserver python ingestion/load_gtfs.py --source data/feeds/<version>.zip
```

Dari komputer host (butuh Python 3):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r orchestration/requirements.txt
bash scripts/run_pipeline.sh
```

## Detail medallion architecture

### Bronze

Satu tabel per file GTFS: `raw_agency`, `raw_routes`, `raw_stops`, `raw_trips`, `raw_stop_times`, `raw_frequencies`, `raw_calendar`, `raw_shapes`, `raw_fare_attributes`, `raw_fare_rules`, `raw_transfers`, `raw_ticketing_*`.

- Semua kolom dari file disimpan sebagai `String`, ditambah `feed_version` dan `loaded_at`.
- Data **tidak** di-`TRUNCATE`. Setiap versi feed disimpan berdampingan, jadi historis terkumpul.
- `raw_feed_versions` mencatat versi yang selesai dimuat: hash, waktu unduh, waktu terbit, ukuran file.

### Silver

| Model | Isi |
|---|---|
| `stg_feed_versions` | Daftar versi, `version_rank = 1` adalah yang terbaru |
| `stg_routes`, `stg_trips`, `stg_fares` | Trim, ubah tipe, tarif per rute |
| `stg_stops` | Koordinat jadi angka; platform dihubungkan ke halte induk (`station_id`) |
| `stg_calendar`, `stg_service_days` | Hari operasional; service aktif per tipe hari (Hari kerja, Sabtu, Minggu) |
| `stg_stop_times`, `stg_frequencies` | Jam `HH:MM:SS` jadi detik; jumlah keberangkatan per periode |
| `stg_trip_departures` | Satu baris per keberangkatan bus dalam sehari |
| `stg_shapes` | Titik lintasan berurutan |

### Gold

| Tabel | Grain |
|---|---|
| `mart_route_summary` | rute |
| `mart_route_hourly_frequency` | rute × tipe hari × jam |
| `mart_service_type_summary` | jenis layanan |
| `mart_stop_connectivity` | halte induk |
| `mart_feed_changes` | rute/halte yang berubah antara dua versi terbaru |

Semua mart memakai versi feed terbaru saja, kecuali `mart_feed_changes`.

## Kualitas data

| Test | Jenis | Tingkat |
|---|---|---|
| `not_null`, `unique`, `accepted_values` | bawaan dbt di `schema.yml` | error |
| `assert_unique_ids_per_feed_version` | id unik per versi | error |
| `assert_references_per_feed_version` | relasi antar tabel di versi yang sama | error |
| `assert_stops_inside_jabodetabek` | koordinat halte masuk akal | error |
| `assert_frequencies_valid` | headway dan jam periode valid | error |
| `warn_routes_without_fare` | rute tanpa aturan tarif | warn |
| `warn_trips_on_inactive_service` | trip dengan periode service yang sudah lewat | warn |

Kenapa ada test relasi sendiri? Test `relationships` bawaan dbt tidak tahu soal `feed_version`. Kalau rute dihapus di versi terbaru tetapi masih ada di versi lama, test bawaan tetap lolos, padahal trip-nya kehilangan rute.

Pada feed 20 November 2026 hasilnya `PASS=29 WARN=1`: warning-nya berasal dari 3 rute Royaltrans (S12R, S14R, S31R) yang tidak punya tarif di feed. Di dashboard tarifnya ditampilkan kosong, bukan "gratis".

Setelah dbt test, Dagster (`validate_warehouse`) memeriksa:

- jumlah baris bronze = silver untuk rute, halte, trip, dan stop_times di versi terbaru;
- setiap mart terisi, kecuali `mart_feed_changes`;
- `mart_route_summary` berisi tepat satu baris per rute.

## Verifikasi hasil

```bash
docker compose exec clickhouse clickhouse-client \
  --user clickhousedev --password adminpass123 \
  --query "SELECT database, table, total_rows FROM system.tables WHERE database IN ('bronze','silver','gold') ORDER BY database, table"
```

Dengan feed yang terbit 20 November 2026, angka utamanya:

| Tabel | Baris |
|---|---|
| `bronze.raw_routes` / `silver.stg_routes` / `gold.mart_route_summary` | 241 |
| `bronze.raw_stops` / `silver.stg_stops` | 8.149 |
| `bronze.raw_stop_times` / `silver.stg_stop_times` | 25.715 |
| `silver.stg_trip_departures` | 67.647 |
| `gold.mart_stop_connectivity` | 7.546 |
| `gold.mart_service_type_summary` | 7 |
| `gold.mart_feed_changes` | 0 (baru satu versi) |

Kalau TransJakarta sudah menerbitkan feed baru, angkanya akan berbeda. Itu normal.

## Mencoba deteksi perubahan feed

`mart_feed_changes` baru terisi setelah ada dua versi feed. Supaya tidak perlu menunggu TransJakarta memperbarui feed, buat versi kedua sendiri:

1. Ambil zip yang sudah diunduh di `data/feeds/<versi>.zip`, lalu ekstrak.
2. Ubah sesuatu di `routes.txt`, misalnya nama sebuah rute. Kemudian zip ulang semua file `.txt`.
3. Muat zip itu:

   ```bash
   docker compose exec dagster-webserver python ingestion/load_gtfs.py --source data/feeds/feed_uji.zip
   ```

4. Jalankan `transjakarta_transform_only_job`.
5. Lihat bagian **Perubahan feed** di dashboard.

Kalau yang dihapus adalah sebuah rute, test `assert_references_per_feed_version` akan gagal karena trip-nya masih menunjuk ke rute itu. Itu memang tugas test ini.

Setelah selesai mencoba, kembalikan data ke feed asli:

```bash
docker compose down -v
docker compose up -d
```

Lalu jalankan job lagi.

## Keterbatasan data

- Ini jadwal rencana dari feed GTFS, bukan realisasi perjalanan bus.
- Jumlah keberangkatan adalah perkiraan dari headway (`exact_times = 0`).
- 142 dari 235 rute yang beroperasi di hari kerja memakai headway yang sama sepanjang pukul 06:00–20:00, sehingga jam sibuk tidak terlihat untuk rute-rute itu.
- Tidak ada data penumpang dan tidak ada wilayah administratif (kota/kecamatan) di halte.
- Feed dipublikasikan oleh PT Transportasi Jakarta di `gtfs.transjakarta.co.id`. Periksa syarat penggunaannya sebelum memakai data untuk publikasi.

## Ide pengembangan

- Tambahkan seed CSV batas wilayah (kota/kecamatan) agar halte bisa dianalisis per wilayah.
- Tambahkan mart jarak antarhalte untuk mencari halte yang terlalu berdekatan atau terlalu berjauhan.
- Gabungkan dengan data cuaca per jam (misalnya dari Open-Meteo) di koordinat halte simpul.
- Kirim notifikasi (Discord/Telegram) dari Dagster setiap ada versi feed baru beserta ringkasan `mart_feed_changes`.

## Troubleshooting

| Gejala | Penyebab | Solusi |
|---|---|---|
| `load_bronze` gagal mengunduh | Tidak ada internet atau situs sumber sedang down | Coba lagi nanti, atau pakai `--source` dengan zip yang sudah ada di `data/feeds/` |
| Run selesai tapi silver/gold "skipped" | Versi feed sama dengan yang terakhir dimuat | Normal. Pakai `force: true` atau `transjakarta_transform_only_job` |
| Dashboard menampilkan error 503 | Tabel gold belum dibuat | Jalankan job sekali sampai sukses |
| Port bentrok | Ada service lain di port yang sama | Ubah port host di `docker-compose.yml` |
| Peta kosong | Tidak ada internet untuk tile OpenStreetMap | Pastikan koneksi internet aktif |
