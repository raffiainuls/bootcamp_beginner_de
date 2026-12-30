# Pertemuan 2 — Konsep ETL

## Slide Presentasi

- [Bootcamp Data Engineering Nusacodes day2 (PDF)](./Bootcamp%20Data%20Engineering%20Nusacodes%20day2.pdf)

## Topik

Konsep ETL: ETL, ELT, EtLT, Reverse ETL, dan pola-pola lainnya.

## Subtopik / Materi

| No | Bagian | Isi |
|---|---|---|
| 01 | Recap Day 1 | Mengingat lagi ETL vs ELT, batch vs streaming, dan peta modern data stack |
| 02 | Bongkar E-T-L | Isi setiap langkah: cara mengambil, mengolah, dan menyimpan data |
| 03 | Keluarga Pola ETL | ETL, ELT, EtLT, Reverse ETL, Streaming, Zero-ETL: kapan dipakai |
| 04 | Konsep Pendukung & Tugas | Istilah penting di dunia kerja, kuis, dan tugas day 2 |

---

## 01 — Recap Day 1

### ETL, ELT, ETLT, & Reverse ETL

| Pola | Gaya | Penjelasan |
|---|---|---|
| **ETL** (Extract, Transform, Load) | Tradisional / on-premise | Data diubah & dibersihkan di server perantara **sebelum** dimuat ke database target. Menghemat ruang penyimpanan, tapi kurang fleksibel. |
| **ELT** (Extract, Load, Transform) | Modern cloud data warehouse | Data mentah dimuat apa adanya ke cloud DW (BigQuery/Snowflake), lalu ditransformasi dengan SQL / dbt. Cepat & fleksibel. |
| **ETLT** (hybrid) | Sanitasi awal + heavy transform | Transformasi ringan (masking PII / enkripsi) di awal (T1), dimuat (L), lalu query analitik berat dijalankan di warehouse (T2). |
| **Reverse ETL** | Operational analytics | Mengirim data hasil olahan dari data warehouse kembali ke aplikasi operasional bisnis (Salesforce, HubSpot, Slack, WhatsApp API). |

![Perbandingan ETL, ELT, ETLT, dan Reverse ETL](../pertemuan-1/assets/Gemini_Generated_Image_zbg7okzbg7okzbg7.jpeg)

### Batch vs Micro-Batch vs Streaming

| Pola | Latency | Cara kerja | Cocok untuk |
|---|---|---|---|
| **Batch** — pengiriman berkala | 4–24 jam | Data dikumpulkan dulu, baru diproses sekaligus (misalnya jam 12 malam) | Laporan keuangan harian & agregasi mingguan; simpel & efisien biaya |
| **Micro-batch** — pengiriman chunks | 1–15 menit | Data diproses dalam kelompok kecil secara berkala | Jembatan antara batch & real-time, contoh Spark Streaming minibatches |
| **Streaming** — continuous conveyor belt | Detik – milidetik | Setiap event diproses saat transaksi terjadi | Fraud detection, monitoring real-time, live stock (Kafka, Debezium, RisingWave) |

![Pola pemrosesan data](../pertemuan-1/assets/pola-pemrosesan-data.png)

### Modern Data Engineering Stack

| No | Lapisan | Tools populer (cloud / SaaS) | Versi open-source self-hosted |
|---|---|---|---|
| 1 | Ingestion | Kafka · Airbyte · Fivetran · Debezium | dlt · Airbyte |
| 2 | Storage | Amazon S3 · Google Cloud Storage · Azure Data Lake | SeaweedFS · Apache Iceberg · Apache Polaris |
| 3 | Processing | Apache Spark · Apache Flink · Databricks | DuckDB · Apache Spark |
| 4 | Transformation | dbt · SQLMesh · Coalesce | dbt · Floe |
| 5 | Orchestration | Apache Airflow · Dagster · Prefect | Dagster |
| 6 | Warehouse & Query | Snowflake · BigQuery · Databricks · Amazon Redshift | Trino (query) · Apache Superset (dashboard) |
| 7 | Quality & Governance | Great Expectations · Soda · DataHub · Unity Catalog | OpenMetadata · Marquez · Grafana · Prometheus · Loki |

Lapisan platform (versi self-hosted): Kubernetes · Terraform · Helm · Keycloak · Vault · Velero.

_Diadaptasi dari infografik "Modern Data Engineering Stack" karya Disha Mukherjee dan diagram OpenDataForge._

---

## 02 — Bongkar E-T-L

### ETL itu Seperti Memasak

ETL = Extract, Transform, Load. Tiga langkah untuk memindahkan data dari sumbernya ke tempat yang siap dipakai untuk analisis.

| Langkah | Di dapur | Di dunia data |
|---|---|---|
| **E — Extract** | Belanja bahan | Ambil data dari tempat asalnya: database aplikasi, file, atau API. |
| **T — Transform** | Cuci, potong, masak | Bersihkan dan olah data supaya rapi, benar, dan siap dipakai. |
| **L — Load** | Sajikan di meja | Simpan hasilnya ke tempat tujuan, misalnya data warehouse, supaya bisa dipakai untuk laporan. |

### Extract: Mengambil Data

**Sumber data — dari mana data diambil?**

- **Database aplikasi** — MySQL, PostgreSQL (OLTP).
- **API** — data dari layanan lain, misalnya payment gateway.
- **File** — CSV, Excel, JSON, Parquet.
- **Event & log** — klik, tonton, aktivitas user di aplikasi.

**Cara mengambil — semua atau yang berubah saja?**

| Cara | Penjelasan | Catatan |
|---|---|---|
| 1. Full load | Ambil semua data setiap kali pipeline jalan. | Simpel, tapi makin lama makin berat. |
| 2. Incremental | Ambil yang baru atau berubah saja, biasanya lewat kolom waktu seperti `updated_at`. | Lebih ringan dan cepat. |
| 3. CDC (Change Data Capture) | Baca catatan perubahan di database, jadi setiap insert, update, dan delete ikut tertangkap. | Paling lengkap, tapi lebih rumit. |

### Transform: Mengolah Data

1. **Cleaning** — buang atau perbaiki data yang salah, misalnya umur -5 tahun atau email kosong.
2. **Standarisasi format** — samakan format: `19/12/2026` dan `2026-12-19` jadi satu format tanggal.
3. **Deduplikasi** — hapus baris yang tercatat dua kali supaya angka tidak dobel.
4. **Join (gabung)** — gabungkan tabel order dengan tabel produk supaya nama produk ikut muncul.
5. **Agregasi** — ringkas data: total penjualan per hari, jumlah user per kota.
6. **Aturan bisnis** — hitung nilai sesuai aturan perusahaan, misalnya siapa yang disebut "pelanggan aktif".

**Lapisan data:** Raw (data mentah) → Staging (sudah dibersihkan) → Mart (siap dipakai dashboard).

### Load: Menyimpan Hasilnya

**Strategi menulis data ke tujuan**

| Strategi | Cara kerja | Cocok untuk |
|---|---|---|
| 1. Full refresh | Hapus isi tabel lama, lalu isi ulang semuanya. | Tabel kecil |
| 2. Append | Tambahkan baris baru di bawah data lama. | Data yang tidak pernah berubah, misalnya log |
| 3. Upsert | Sudah ada → diperbarui. Belum ada → ditambahkan. | Data yang bisa berubah, misalnya status order |

**Mau menyimpan riwayat perubahan? (SCD = Slowly Changing Dimension)**

- **SCD Tipe 1: timpa nilai lama** — pelanggan pindah alamat, yang tersimpan hanya alamat baru. Riwayatnya hilang.
- **SCD Tipe 2: simpan semua versi** — alamat lama tetap ada, lengkap dengan tanggal mulai dan selesai berlakunya.

---

## 03 — Keluarga Pola ETL

ETL bukan satu-satunya cara memindahkan data.

### ETL: Extract → Transform → Load

Data diolah dulu di luar warehouse, baru hasil bersihnya disimpan.

**Alur:** Sumber data (database, API, file) → Extract (ambil data) → Transform (di server ETL) → Load (simpan hasil bersih) → Data warehouse (siap dianalisis).

- **Kapan dipakai**
  - Data harus disaring dulu sebelum disimpan.
  - Database tujuan kecil atau mahal, atau sistem lama (on-premise).
- **Kelebihan**
  - Yang masuk warehouse sudah bersih dan rapi.
  - Hemat ruang penyimpanan.
- **Kekurangan**
  - Data mentah tidak ikut disimpan: aturan berubah berarti tarik ulang dari sumber.
  - Server ETL bisa jadi titik lambat (bottleneck).
- **Contoh tools:** Python (pandas) · Talend · Informatica · SSIS.

![Diagram proses ETL](../pertemuan-1/assets/Gemini_Generated_Image_sjldltsjldltsjld.jpeg)

#### Arsitektur Batch Data Pipeline dengan ETL

1. **MySQL (OLTP database)** — data order & produk dari aplikasi toko online.
2. **Python (Extract)** — script menarik data transaksi kemarin dari MySQL.
3. **Pandas (Transform)** — membersihkan, menggabungkan & menghitung total penjualan di server ETL.
4. **Python (Load)** — script memuat hasil yang sudah rapi ke datamart.
5. **Datamart (OLAP database)** — tabel penjualan siap dibaca dashboard tim bisnis tiap pagi.

- **Orkestrasi:** Airflow menjalankan job ETL ini otomatis tiap malam.
- **Ciri ETL:** transform terjadi sebelum load. Data mentah tidak ikut disimpan, jadi kalau rumus berubah harus tarik ulang dari sumber.

### ELT: Extract → Load → Transform

Data mentah disimpan dulu di warehouse, lalu diolah di dalam warehouse pakai SQL.

**Alur:** Sumber data (database, API, file) → Extract (ambil data) → Load (simpan data mentah) → Data warehouse (tempat data mentah) → Transform (SQL / dbt di warehouse).

- **Kapan dipakai**
  - Punya warehouse modern yang kuat (BigQuery, Snowflake, ClickHouse).
  - Kebutuhan analisis sering berubah.
- **Kelebihan**
  - Data mentah tersimpan: bisa diolah ulang kapan saja.
  - Analisis baru cukup ditambah dengan SQL.
- **Kekurangan**
  - Butuh ruang penyimpanan lebih besar.
  - Data sensitif ikut masuk kalau tidak hati-hati.
- **Contoh tools:** dlt · Airbyte · Fivetran (Extract-Load) · dbt · SQLMesh (Transform).

![Diagram proses ELT](../pertemuan-1/assets/Gemini_Generated_Image_hwqq8xhwqq8xhwqq.jpeg)

#### Arsitektur Batch Data Pipeline dengan ELT

1. **MySQL (OLTP database)** — sumber data operasional aplikasi (Main & WMS).
2. **dlt (Extract & Load)** — menarik data yang baru berubah (`updated_at`) dan memuatnya apa adanya.
3. **ClickHouse (data warehouse)** — menyimpan data mentah di tabel `raw_*` sebelum diolah.
4. **dbt (Transform dengan SQL)** — mengolah raw → staging → datamart pakai SQL, plus tes kualitas data.
5. **Datamart (OLAP database)** — tabel datamart di ClickHouse, siap dibaca dashboard Kemenkes.

- **Orkestrasi:** Dagster menjadwalkan & memantau semua job dlt dan dbt.
- **Ciri ELT:** load dulu, transform belakangan di dalam warehouse. Rumus berubah? Cukup jalankan ulang dbt dari data raw yang sudah ada.

#### Pipeline Pertama yang Harus Kamu Bangun

| Langkah | Opsi 1 · ETL (transform dulu di luar OLAP, baru load) | Opsi 2 · ELT (load dulu ke OLAP, transform di dalamnya) |
|---|---|---|
| 1 | Ambil data dari 1 API publik (Python + requests) | Ambil data dari 1 API publik (Python + requests) |
| 2 | Simpan data mentah (file JSON / Parquet atau database OLTP) | Simpan data mentah (file JSON / Parquet atau database OLTP) |
| 3 | Bersihkan / transformasi (Polars: rename kolom, buang null, deduplikasi) | Load ke OLAP: data mentah apa adanya ke tabel raw |
| 4 | Load ke OLAP: tabel yang sudah bersih & siap dianalisis | Bersihkan / transformasi dengan SQL (misal dbt) langsung di dalam OLAP |
| 5 | Jawab pertanyaan bisnis dengan 3 query SQL analitik | Jawab pertanyaan bisnis dengan 3 query SQL analitik |

Bisa menjelaskan setiap panah di atas dan kenapa ada? Kamu sudah di atas 80% pelamar entry-level.

### EtLT: Extract → t → Load → T

Olahan ringan (t kecil) sebelum load, olahan berat (T besar) di dalam warehouse.

**Alur:** Sumber data (database, API, file) → Extract (ambil data) → t kecil (samarkan data sensitif) → Load (ke warehouse) → T besar (SQL / dbt di warehouse).

- **Kapan dipakai**
  - Ada data sensitif (NIK, nomor HP) yang tidak boleh masuk warehouse apa adanya.
  - Ada data yang formatnya rusak dan bikin load gagal.
- **Kelebihan**
  - Aman untuk data sensitif.
  - Tetap fleksibel seperti ELT.
- **Kekurangan**
  - Ada dua tempat olahan yang harus dirawat.
  - Harus disepakati mana yang masuk t, mana yang masuk T.
- **Contoh tools:** dlt / Airbyte + langkah masking (t) · dbt (T).

![Diagram proses ETLT](../pertemuan-1/assets/Gemini_Generated_Image_9hu7t89hu7t89hu7.jpeg)

### Reverse ETL: Warehouse → Aplikasi Bisnis

Arah sebaliknya: hasil olahan di warehouse dikirim balik ke aplikasi yang dipakai tim bisnis.

**Alur:** Data warehouse (data sudah diolah) → Pilih data (misalnya segmen pelanggan) → Sinkronkan (kirim lewat API) → Aplikasi bisnis (CRM, email, WhatsApp) → Tim bisnis (langsung beraksi).

- **Kapan dipakai**
  - Tim marketing atau sales butuh data di aplikasi yang mereka pakai, bukan di dashboard.
  - Contoh: pelanggan yang 30 hari tidak belanja dikirimi promo.
- **Kelebihan**
  - Data langsung dipakai untuk aksi.
  - Angka di aplikasi sama dengan di warehouse.
- **Kekurangan**
  - Data salah di warehouse ikut terkirim ke pelanggan.
  - Harus menjaga batas (limit) API aplikasi tujuan.
- **Contoh tools:** Hightouch · Census · script Python + API aplikasi.

![Diagram proses Reverse ETL](../pertemuan-1/assets/Gemini_Generated_Image_p9odjyp9odjyp9od.jpeg)

### Streaming ETL / CDC: Data Terus Mengalir

Data diproses setiap ada kejadian baru, bukan menunggu jadwal harian.

**Alur:** Aplikasi / DB (sumber kejadian) → CDC / event (tangkap perubahan) → Message queue (antrean, misalnya Kafka) → Transform (diolah per event) → Database OLAP (angka selalu terbaru).

- **Kapan dipakai**
  - Butuh angka yang selalu terbaru: dashboard real-time, deteksi fraud.
  - Notifikasi yang harus terkirim dalam hitungan detik.
- **Kelebihan**
  - Data selalu segar (hitungan detik).
  - Beban tersebar, tidak menumpuk di satu jadwal.
- **Kekurangan**
  - Lebih rumit dibangun dan dirawat.
  - Sistem harus jalan 24 jam, biaya lebih besar.
- **Contoh tools:** Debezium · Kafka · Flink · Spark Streaming · RisingWave.

#### Arsitektur Real-Time Streaming Data Pipeline

1. **MySQL (OLTP database)** — sumber data transaksi utama; binlog mencatat setiap perubahan.
2. **Debezium (CDC agent)** — membaca binlog MySQL & mengubah transaksi menjadi JSON event stream.
3. **Kafka (message bus)** — message broker yang tangguh & durable untuk menampung stream event.
4. **RisingWave (stream SQL engine)** — mengeksekusi SQL terus-menerus & membuat materialized view live.
5. **Datamart (OLAP database)** — hasil agregasi real-time siap dikonsumsi dashboard Kemenkes.

![Arsitektur real-time streaming](../pertemuan-1/assets/arsitektur-real-time-streaming.png)

### Zero-ETL: Tanpa Pipeline Buatan Sendiri

Layanan cloud menyalin data dari database aplikasi ke warehouse secara otomatis.

**Alur:** Database aplikasi (misalnya Amazon Aurora) → Replikasi otomatis (fitur bawaan cloud) → Data warehouse (misalnya Amazon Redshift) → Transform (SQL di warehouse) → Dashboard (siap dipakai).

- **Kapan dipakai**
  - Sumber dan warehouse ada di satu penyedia cloud yang punya fitur ini.
  - Butuh data cepat tanpa tim besar untuk merawat pipeline.
- **Kelebihan**
  - Tidak perlu membangun dan merawat pipeline.
  - Data sampai ke warehouse dengan cepat.
- **Kekurangan**
  - Terkunci di satu penyedia cloud.
  - Pilihan sumber terbatas, transformasi tetap dikerjakan sendiri.
- **Contoh layanan:** Amazon Aurora zero-ETL integration dengan Amazon Redshift.

### Perbandingan Semua Pola

| Pola | Urutan langkah | Transform terjadi di mana | Cocok untuk |
|---|---|---|---|
| ETL | E → T → L | Di luar warehouse (server ETL) | Data harus bersih sebelum disimpan |
| ELT | E → L → T | Di dalam warehouse (SQL / dbt) | Warehouse kuat, analisis sering berubah |
| EtLT | E → t → L → T | Ringan sebelum load, berat di warehouse | Ada data sensitif |
| Reverse ETL | Warehouse → aplikasi | Sudah selesai di warehouse | Tim bisnis butuh data di aplikasinya |
| Streaming ETL | Terus-menerus per event | Saat data mengalir | Butuh data real-time |
| Zero-ETL | Replikasi otomatis | Di dalam warehouse | Sumber dan tujuan di satu cloud |

### Pilih Pola yang Mana?

Jawab dari atas ke bawah. Begitu ada jawaban "ya", itu pola yang paling cocok.

| No | Pertanyaan | Kalau "ya" |
|---|---|---|
| 1 | Hasil olahan harus dikirim ke aplikasi bisnis (CRM, email, WhatsApp)? | Reverse ETL |
| 2 | Butuh data real-time, dalam hitungan detik? | Streaming ETL / CDC |
| 3 | Sumber dan warehouse di satu cloud yang punya replikasi otomatis? | Zero-ETL |
| 4 | Ada data sensitif yang tidak boleh masuk warehouse apa adanya? | EtLT |
| 5 | Punya warehouse yang kuat dan tim yang nyaman pakai SQL? | ELT |
| 6 | Database tujuan kecil atau mahal, atau sistem lama (on-premise)? | ETL |

---

## 04 — Konsep Pendukung & Tugas

### Konsep Pendukung yang Wajib Tahu

1. **Idempotent** — pipeline dijalankan ulang 2 kali, hasilnya tetap sama. Tidak ada data dobel.
2. **Backfill** — mengisi ulang data periode lama, misalnya setelah ada bug selama seminggu.
3. **Schema evolution** — struktur di sumber berubah: kolom baru atau nama kolom diganti. Pipeline harus siap.
4. **Data quality check** — cek otomatis: jumlah baris cocok, kolom penting tidak kosong, tidak ada duplikat.
5. **Late-arriving data** — data yang datang terlambat, misalnya transaksi kemarin baru masuk hari ini.
6. **Orchestration** — mengatur jadwal dan urutan job: job B jalan setelah job A selesai (Airflow, Dagster).

Semua konsep ini akan kita praktikkan di sesi-sesi berikutnya.

### Kuis: Tebak Polanya!

Pilihan: ETL · ELT · EtLT · Reverse ETL · Streaming ETL · Zero-ETL

| | Cerita |
|---|---|
| A | Aplikasi ojek online menampilkan posisi driver dan jumlah order di dashboard yang update setiap detik. |
| B | Tim data menyimpan semua data mentah ke BigQuery, lalu analis membuat tabel laporan pakai SQL. |
| C | Bank mengenkripsi nomor rekening sebelum data masuk warehouse, sisanya diolah di warehouse. |
| D | Daftar pelanggan VIP dari warehouse dikirim otomatis ke aplikasi CRM tim sales setiap pagi. |
| E | Script di server kantor mengolah data penjualan, lalu hanya ringkasannya yang disimpan ke database laporan. |

<details>
<summary>Jawaban kuis</summary>

| | Jawaban |
|---|---|
| A | Streaming ETL |
| B | ELT |
| C | EtLT |
| D | Reverse ETL |
| E | ETL |

</details>

---

## Tugas

**Tugas 2: Memahami Konsep ETL.** Kerjakan 4 bagian di bawah, lalu kumpulkan dalam satu dokumen penjelasan.

### Bagian 1 — ETL di Kehidupan Sehari-hari

Pilih satu kegiatan sehari-hari (memasak, mencuci baju, belanja). Jelaskan mana Extract, Transform, dan Load.

### Bagian 2 — Tebak Polanya

Baca 5 cerita berikut. Tulis polanya (ETL / ELT / EtLT / Reverse ETL) dan alasannya dalam 1–2 kalimat.

1. Sebuah toko membersihkan data penjualannya dulu, baru menyimpannya ke gudang data.
2. Sebuah perusahaan menyimpan semua data mentah ke gudang data apa adanya, lalu mengolahnya di sana setiap kali dibutuhkan.
3. Sebuah rumah sakit menyamarkan nomor KTP pasien sebelum data disimpan, lalu sisa datanya diolah belakangan di gudang data.
4. Data pelanggan yang lama tidak belanja diambil dari gudang data, lalu dikirim ke aplikasi tim marketing untuk dikirimi promo.
5. Sebuah startup punya gudang data yang kuat dan tim yang jago SQL, jadi mereka memilih memindahkan data dulu baru mengolahnya.

### Bagian 3 — Tabel Perbandingan

Isi tabel ini:

| | ETL | ELT | EtLT | Reverse ETL |
|---|---|---|---|---|
| Urutan langkah | | | | |
| Transform di mana | | | | |
| Contoh penggunaan | | | | |

### Bagian 4 — Jelaskan ke Orang Awam

Maksimal 1 paragraf: apa itu ETL, seolah menjelaskan ke orang tua atau teman yang bukan orang IT.

**Bonus (tidak wajib):** gambar alur data sederhana dari aplikasi favoritmu dengan tangan, lalu foto dan tempel di dokumen.

### Pengumpulan

- **Format:** satu dokumen (Google Docs / Word / PDF).
- **Nama file:** `Tugas Day 2 - Nama Lengkap`.
- **Deadline:** diumumkan oleh mentor.
