# Pertemuan 1 — Fundamental Data Engineering

## Slide Presentasi

- [Bootcamp Data Engineering Nusacodes day1 (PDF)](./Bootcamp%20Data%20Engineering%20Nusacodes%20day1.pdf)

## Topik

Fundamental Data Engineering: apa itu data engineer, cara mulai belajar, keseharian kerja, dan peran data engineer di era AI.

## Subtopik / Materi

| No | Bagian | Isi |
|---|---|---|
| 01 | Apa Itu Data Engineer | Definisi, masalah yang dipecahkan, dan bedanya dengan role data lain |
| 02 | Journey Belajar | Urutan belajar yang benar, salah jalan yang sering terjadi, dan portofolio |
| 03 | Keseharian Kerja | Siklus proyek, satu hari kerja riil, on-call, dan kerja lintas tim |
| 04 | DE di Era AI | Apa yang digantikan AI, apa yang tidak, dan cara bersikap |

---

## 01 — Apa Itu Data Engineer

### Definisi

Data Engineer adalah orang yang memastikan data berpindah dari sumbernya ke tempat yang bisa dipakai, secara otomatis, akurat, dan tepat waktu.

- **Berpindah** — menarik data dari app, database, API pihak ketiga, file Excel, dan log server.
- **Otomatis** — bukan dikerjakan manual tiap pagi oleh manusia, tapi dijalankan oleh scheduler.
- **Akurat & tepat waktu** — angka salah berarti keputusan salah; data telat berarti keputusannya basi.

### Mengenal Sang Arsitek Pipa Data

Data Engineer adalah spesialis yang membangun infrastruktur dasar: memastikan data mengalir lancar, tersimpan aman, dan siap dikonsumsi.

1. **Ingest (menyedot air)** — pompa penyedot: mengambil data dari sumbernya, seperti API dan database.
2. **Transform (penyaringan)** — membasuh data kotor, membuang duplikasi, dan menyeragamkan format.
3. **Serve (distribusi)** — menyajikan data ke dashboard atau model ML, seperti tandon raksasa yang siap diminum.

![Arsitektur dasar pipeline data](./assets/arsitektur-pipeline-data.png)

_Ilustrasi tahapan ingest, transform, dan serve._

### Analogi Dapur

| Di dapur | Di dunia data |
|---|---|
| Bahan mentah dari pasar | Data mentah dari sumber (raw layer) |
| Kulkas & gudang | Database / data warehouse / data lake |
| Jalur distribusi & SOP dapur | Data Engineer |
| Koki yang memasak | Data Analyst / Data Scientist |
| Menu untuk pelanggan | Dashboard, laporan, model ML |
| Manajer penentu menu | Product Manager / stakeholder |

DE sering disebut "role yang tidak terlihat". Kalau bekerja baik, tidak ada yang sadar dia ada. Kalau gagal, semua orang tahu: koki terbaik pun tak bisa memasak kalau rantai distribusinya bocor.

### Masalah yang Dipecahkan

1. **Data tersebar di mana-mana** — PostgreSQL aplikasi, spreadsheet sales, API vendor, CSV partner; tidak ada satu tempat.
2. **Data kotor** — nama kolom beda-beda (`user_id`, `userId`, `User ID`), format tanggal campur, duplikat, `NULL`.
3. **Harus siap dipakai, bukan cuma tersimpan** — analyst tak mau menulis 200 baris JOIN tiap membuka dashboard, jadi DE menyiapkan tabel rapi (star schema).
4. **Kebutuhannya berulang setiap hari** — sekali manual masih wajar; data baru tiap pagi jam 6 wajib otomatis.

> Coba bayangkan: marketing minta laporan penjualan per provinsi tiap Senin jam 7 pagi. Kalau DE sakit sebulan, berapa lama mereka bertahan dengan laporan manual hasil copy-paste dari 6 file?

### Empat Jenis Data Engineer

| Jenis | Fokus | Tools | Cocok kalau |
|---|---|---|---|
| Data Platform / Infrastructure | Mengurus server & fondasinya | AWS/GCP, Terraform, Kubernetes, Snowflake/BigQuery | Suka ngoprek server |
| ETL / Pipeline Engineer | Memindahkan data tiap hari | Airflow, dbt, Spark, Kafka | Suka mikir alur & SQL |
| Analytics Engineer | Merapikan data untuk bisnis | dbt, SQL, BigQuery/Snowflake | Suka SQL & bikin tabel |
| ML / MLOps Engineer | Menyiapkan data untuk AI | Feature store, Spark, Python, MLOps | Suka AI & data real-time |

Jangan lihat judul lowongannya saja. Baca bagian "Tanggung Jawab": banyak membahas Kubernetes & Terraform berarti pekerjaan platform; banyak membahas dbt & metrik berarti Analytics Engineer.

### Pola Pertumbuhan Kebutuhan DE

1. 1 analyst + Excel — masih bisa manual.
2. 3 analyst + 5 dashboard — mulai copy-paste berulang.
3. 10 orang, angka beda antar tim — krisis kepercayaan data. **Di sini DE dipanggil.**
4. Tim data 30 orang + AI/ML — DE jadi tulang punggung.

Gejala perusahaan butuh DE:

- Tiap divisi punya definisi "penjualan" berbeda.
- Laporan mingguan dibuat manual setiap Senin.
- Analyst menghabiskan 60% waktu hanya untuk mengambil & membersihkan data.
- Angka dashboard dan Excel tidak pernah cocok.
- Sistem sempat mati, dan tidak ada yang tahu kapan data terakhir berhasil diupdate.

### Bagaimana Tim Data Bekerja?

- **Sumber data — Tim Aplikasi** (BE, FE, QA, Helpdesk): membangun aplikasi & menghasilkan data.
- **Jalur data — Aliran Data Mentah**: data mengalir otomatis melalui pipa digital (pipeline).
- **Pengolah data — Tim Data**: mengolah data menjadi insight & fitur pintar.

Contoh nyata: notifikasi otomatis "Stok Hampir Habis" di aplikasi belanja online bekerja berkat pipeline data real-time yang langsung mengolah setiap transaksi.

### Alur Kerja Tim Data

1. **Lapisan Aplikasi** — tim backend & QA membangun fitur aplikasi yang menghasilkan data transaksi mentah. _(Sumber data mentah)_
2. **Data Engineer** — membangun pipeline otomatis; membersihkan, merapikan, dan menyiapkan data di data warehouse pusat. _(Menyediakan data siap pakai)_
3. **Pengguna Data** — tim DA, DS, dan BI memakai data bersih untuk model ML, dashboard, dan laporan bisnis. _(Analitik & ML)_
4. **Insight untuk Aksi** — insight dikembalikan ke bisnis untuk mendukung keputusan operasional secara cepat. _(Nilai bisnis)_

- **Ketergantungan alur kerja:** tanpa pipeline otomatis buatan Data Engineer, analis menghabiskan 80% waktunya hanya untuk membersihkan data kotor.
- **Dampak nyata:** notifikasi stok kritis diproses seketika lewat pipeline real-time, tanpa query database manual yang berat.

![Alur kerja tim data](./assets/alur-tim-data.png)

_Ilustrasi alur data dari lapisan aplikasi hingga menjadi insight untuk aksi._

### Spektrum Kemampuan Data

- **Zona 1 — Infra & Backend**
  - **Data Architect** — merancang cetak biru data perusahaan dan kerangka tata kelola (governance).
  - **Data Engineer** — membangun, mengotomasi, dan merawat pipeline data yang scalable. _(Fokus bootcamp ini)_
- **Zona 2 — Analisis & Bisnis**
  - **Analytics Engineer** — mengubah data mentah menjadi model SQL yang modular.
  - **Data Analyst** — menganalisis data historis menjadi insight bisnis.
  - **BI Developer** — membuat KPI interaktif dan dashboard operasional.
  - **Business Analyst** — menerjemahkan kebutuhan bisnis ke bahasa teknis.
- **Zona 3 — Prediksi Lanjutan**
  - **Data Scientist** — memakai statistik lanjutan untuk memprediksi tren ke depan.
  - **ML Engineer** — men-deploy model machine learning yang scalable ke production.

![Peran dalam ekosistem data](./assets/peran-ekosistem-data.png)

_Spektrum peran dalam ekosistem data modern._

### Siapa Mengerjakan Apa?

| Role | Pertanyaan yang dijawab | Output utama | Bahasa utama |
|---|---|---|---|
| Data Engineer (DE) | "Bagaimana data ini sampai ke sini, dan bisa dipercaya?" | Pipeline, tabel bersih, dataset siap pakai | Python + SQL |
| Data Analyst (DA) | "Apa yang terjadi dan kenapa?" | Dashboard, laporan, insight | SQL + BI tool |
| Data Scientist (DS) | "Apa yang akan terjadi & apa rekomendasinya?" | Model statistik/ML, eksperimen | Python + statistik |
| ML Engineer (MLE) | "Bagaimana model ini jalan di produksi?" | Model terserve, API inference, monitoring | Python + infra |
| Analytics Engineer (AE) | "Bagaimana merapikan logika bisnis agar konsisten?" | Model dbt, definisi metrik terpusat | SQL (dbt) + sedikit Python |
| Platform / Infra Engineer | "Bagaimana semua ini jalan tanpa gangguan?" | Cluster, CI/CD, Kubernetes, observability | Bash / Go / Terraform |

---

## 02 — Journey Belajar

### Empat Fondasi yang Wajib Dikuasai

1. **Python (bahasa logika pipeline) — resep & SOP data**
   - Bahasa standar industri untuk menjalankan skrip ETL/ELT dan manipulasi data.
   - Dipakai untuk parsing JSON, koneksi API/database, error handling, dan otomatisasi.
2. **Docker (environment isolation) — dapur instan portable**
   - Menjalankan database (PostgreSQL/MySQL), Kafka, atau Airflow dalam hitungan detik.
   - Menghindari konflik dependency ("it works on my machine") di dalam tim.
3. **CLI (Command Line Interface) — navigasi & kontrol server**
   - Penguasaan dasar terminal Linux/Unix untuk navigasi direktori dan server remote.
   - Menjalankan perintah docker, mengatur file permission, memeriksa log, dan menjalankan skrip di background.
4. **Git (version control system) — buku sejarah kode**
   - Mencatat seluruh riwayat perubahan skrip pipeline: siapa, kapan, dan apa yang berubah.
   - Memungkinkan kolaborasi tim, branching fitur, dan rollback instan jika terjadi bug.

![Fondasi data engineer](./assets/fondasi-data-engineer.png)

_Empat fondasi: Python, Docker, CLI, dan Git._

![Analogi Python](./assets/analogi_python.jpeg)

_Python seperti resep masakan: langkah-langkah terurut untuk mengolah bahan mentah menjadi hasil akhir._

![Analogi Docker](./assets/analogi-docker.jpeg)

_Docker seperti dapur portable yang sudah membawa semua bahan dan alat._

![Analogi Git](./assets/analogi-git.jpeg)

_Git seperti buku sejarah resep yang mencatat setiap perubahan._

### Roadmap 4 Fase Menjadi Data Engineer

| Fase | Durasi | Fokus | Materi | Hasil |
|---|---|---|---|---|
| 1 | 1–2 bulan | Fondasi | CLI & Git dasar, Python dasar, Docker dasar | Bisa menjalankan script & database sendiri di laptop |
| 2 | 2–3 bulan | **Inti Data Engineering (paling penting)** | SQL dasar–lanjut, konsep ETL/ELT, ingest API ke database | Punya pipeline pertama yang benar-benar jalan |
| 3 | 2–3 bulan | Modern Data Stack | Data modeling (star schema), dbt, orkestrasi (Prefect/Airflow) | Pipeline otomatis, terdokumentasi, ada tes kualitas |
| 4 | Jalan terus | Cloud | S3/GCS, BigQuery, Snowflake, Spark, streaming (Kafka) | Siap kerja di perusahaan menengah–besar |

- **Aturan emas:** jangan lompat ke Fase 3 sebelum Fase 2 selesai. Ini kesalahan nomor satu pemula.
- **Realistis:** Fase 1–2 sekitar 3–4 bulan (1–2 jam/hari). Hanya akhir pekan? Kalikan dua. Janji "2 minggu jadi DE"? Curigai.

### Naik Level Jadi Data Engineer

1. **Beginner — pondasi dasar:** SQL, Python, Linux, databases. _(Kamu di sini)_
2. **Junior — mulai bikin pipeline:** ETL/ELT, data warehousing, APIs, Git, scheduling.
3. **Mid-Level — pipeline skala produksi:** Airflow, dbt, Spark/Kafka, cloud storage, data modeling.
4. **Senior — merancang sistem besar:** distributed systems, cloud architecture, streaming, governance, optimization.
5. **Modern AI-Ready — data siap dipakai AI:** vector databases, RAG pipelines, feature stores, LLM data workflows, data quality.

![Jenjang kemampuan data engineer](./assets/jenjang-data-engineer.png)

_Diadaptasi dari infografik "Data Engineering" karya Sumit Gupta._

### ETL, ELT, ETLT, & Reverse ETL

| Pola | Gaya | Penjelasan |
|---|---|---|
| **ETL** (Extract, Transform, Load) | Tradisional / on-premise | Data diubah & dibersihkan di server perantara **sebelum** dimuat ke database target. Menghemat ruang penyimpanan, tapi kurang fleksibel. |
| **ELT** (Extract, Load, Transform) | Modern cloud data warehouse | Data mentah dimuat apa adanya ke cloud DW (BigQuery/Snowflake), lalu ditransformasi dengan SQL / dbt. Cepat & fleksibel. |
| **ETLT** (hybrid) | Sanitasi awal + heavy transform | Transformasi ringan (masking PII / enkripsi) di awal (T1), dimuat (L), lalu query analitik berat dijalankan di warehouse (T2). |
| **Reverse ETL** | Operational analytics | Mengirim data hasil olahan dari data warehouse kembali ke aplikasi operasional bisnis (Salesforce, HubSpot, Slack, WhatsApp API). |

![Perbandingan ETL, ELT, ETLT, dan Reverse ETL](./assets/Gemini_Generated_Image_zbg7okzbg7okzbg7.jpeg)

_Ringkasan perbandingan pola integrasi data._

![Diagram proses ETL](./assets/Gemini_Generated_Image_sjldltsjldltsjld.jpeg)

![Diagram proses ELT](./assets/Gemini_Generated_Image_hwqq8xhwqq8xhwqq.jpeg)

![Diagram proses ETLT](./assets/Gemini_Generated_Image_9hu7t89hu7t89hu7.jpeg)

![Diagram proses Reverse ETL](./assets/Gemini_Generated_Image_p9odjyp9odjyp9od.jpeg)

### Batch vs Micro-Batch vs Streaming

| Pola | Latency | Cara kerja | Cocok untuk |
|---|---|---|---|
| **Batch** — pengiriman berkala | 4–24 jam | Data dikumpulkan dulu, baru diproses sekaligus (misalnya jam 12 malam) | Laporan keuangan harian & agregasi mingguan; simpel & efisien biaya |
| **Micro-batch** — pengiriman chunks | 1–15 menit | Data diproses dalam kelompok kecil secara berkala | Jembatan antara batch & real-time, contoh Spark Streaming minibatches |
| **Streaming** — continuous conveyor belt | Detik – milidetik | Setiap event diproses saat transaksi terjadi | Fraud detection, monitoring real-time, live stock (Kafka, Debezium, RisingWave) |

![Pola pemrosesan data](./assets/pola-pemrosesan-data.png)

_Perbandingan batch, micro-batch, dan streaming._

### Arsitektur Real-Time Streaming Data Pipeline

1. **MySQL (OLTP database)** — sumber data transaksi utama; binlog mencatat setiap perubahan.
2. **Debezium (CDC agent)** — membaca binlog MySQL & mengubah transaksi menjadi JSON event stream.
3. **Kafka (message bus)** — message broker yang tangguh & durable untuk menampung stream event.
4. **RisingWave (stream SQL engine)** — mengeksekusi SQL terus-menerus & membuat materialized view live.
5. **Datamart (OLAP database)** — hasil agregasi real-time siap dikonsumsi dashboard Kemenkes.

![Arsitektur real-time streaming](./assets/arsitektur-real-time-streaming.png)

_Contoh arsitektur real-time streaming data pipeline._

### Arsitektur Batch Data Pipeline dengan ETL

1. **MySQL (OLTP database)** — data order & produk dari aplikasi toko online.
2. **Python (Extract)** — script menarik data transaksi kemarin dari MySQL.
3. **Pandas (Transform)** — membersihkan, menggabungkan & menghitung total penjualan di server ETL.
4. **Python (Load)** — script memuat hasil yang sudah rapi ke datamart.
5. **Datamart (OLAP database)** — tabel penjualan siap dibaca dashboard tim bisnis tiap pagi.

- **Orkestrasi:** Airflow menjalankan job ETL ini otomatis tiap malam.
- **Ciri ETL:** transform terjadi sebelum load. Data mentah tidak ikut disimpan, jadi kalau rumus berubah harus tarik ulang dari sumber.

### Arsitektur Batch Data Pipeline dengan ELT

1. **MySQL (OLTP database)** — sumber data operasional aplikasi (Main & WMS).
2. **dlt (Extract & Load)** — menarik data yang baru berubah (`updated_at`) dan memuatnya apa adanya.
3. **ClickHouse (data warehouse)** — menyimpan data mentah di tabel `raw_*` sebelum diolah.
4. **dbt (Transform dengan SQL)** — mengolah raw → staging → datamart pakai SQL, plus tes kualitas data.
5. **Datamart (OLAP database)** — tabel datamart di ClickHouse, siap dibaca dashboard Kemenkes.

- **Orkestrasi:** Dagster menjadwalkan & memantau semua job dlt dan dbt.
- **Ciri ELT:** load dulu, transform belakangan di dalam warehouse. Rumus berubah? Cukup jalankan ulang dbt dari data raw yang sudah ada.

### SQL: Skill yang Tidak Bisa Ditawar

1. `SELECT`, `WHERE`, `ORDER BY`, `LIMIT` — dasar mengambil data.
2. `JOIN` + `GROUP BY` + agregasi — inner/left join, `SUM`, `COUNT`, `AVG`.
3. `CASE WHEN` — logika kondisional.
4. CTE (`WITH … AS`) — query yang bisa dibaca manusia.
5. Window functions — `ROW_NUMBER`, `RANK`, `LAG`/`LEAD` untuk analisis kronologis.
6. `INSERT`, `UPDATE`, `CREATE TABLE` — tipe data & constraint.

Kalau cuma boleh bawa satu skill dari pertemuan ini, bawa SQL. DE menghabiskan mayoritas harinya di SQL.

**Latihan yang jujur:** jangan hafal sintaks. Ambil satu dataset nyata, tulis 20 pertanyaan bisnis, lalu jawab semuanya dengan SQL. Lebih berguna daripada menonton 40 jam tutorial.

### Pipeline Pertama yang Harus Kamu Bangun

| Langkah | Opsi 1 · ETL (transform dulu di luar OLAP, baru load) | Opsi 2 · ELT (load dulu ke OLAP, transform di dalamnya) |
|---|---|---|
| 1 | Ambil data dari 1 API publik (Python + requests) | Ambil data dari 1 API publik (Python + requests) |
| 2 | Simpan data mentah (file JSON / Parquet atau database OLTP) | Simpan data mentah (file JSON / Parquet atau database OLTP) |
| 3 | Bersihkan / transformasi (Polars: rename kolom, buang null, deduplikasi) | Load ke OLAP: data mentah apa adanya ke tabel raw |
| 4 | Load ke OLAP: tabel yang sudah bersih & siap dianalisis | Bersihkan / transformasi dengan SQL (misal dbt) langsung di dalam OLAP |
| 5 | Jawab pertanyaan bisnis dengan 3 query SQL analitik | Jawab pertanyaan bisnis dengan 3 query SQL analitik |

Bisa menjelaskan setiap panah di atas dan kenapa ada? Kamu sudah di atas 80% pelamar entry-level.

### Modern Data Engineering Stack

Tujuh lapisan yang dibutuhkan setiap data pipeline, dengan tools populer dan versi open-source yang bisa di-host sendiri:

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

![Modern data engineering stack](./assets/modern-data-engineering-stack.png)

_Diadaptasi dari infografik "Modern Data Engineering Stack" karya Disha Mukherjee dan diagram OpenDataForge._

---

## 03 — Keseharian Kerja Riil Data Engineer

**Pesan inti:** kerja DE bukan seharian menulis kode baru yang keren. Sebagian besar waktu dipakai untuk menjaga yang sudah ada tetap jalan, berkomunikasi, dan membereskan data yang tidak rapi.

### Mitos vs Realita

| Mitos | Realita |
|---|---|
| Seharian ngoding pipeline baru | ~30% bikin baru, ~70% maintain, debug, diskusi |
| Bekerja sendiri di ruangan gelap | Rapat dengan analyst, PM, backend engineer tiap minggu |
| Data selalu rapi dan bersih | Data sumber berubah seenaknya tanpa kabar |
| Sekali bikin, jalan selamanya | Sumber & skema berubah, pipeline perlu dirawat |
| Selesai kalau kode di-merge | Kerjaan baru mulai: pantau produksi, jaga SLA |
| AI akan gantikan semua | AI bantu menulis kode, tapi tak bertanggung jawab saat pipeline mati jam 3 pagi |

### Tujuh Tahap Proyek dan Porsi Waktunya

| Tahap | Isi | Porsi |
|---|---|---|
| 1. Discovery | "Sebenarnya kamu butuh apa?" | 15% |
| 2. Desain | Pilih sumber, rancang tabel, tentukan SLA | 15% |
| 3. Development | Tulis extract / transform / load | 20% |
| 4. Testing | Uji data aneh, edge case, data kosong | 10% |
| 5. Deploy | Naikkan ke produksi, pasang jadwal | 5% |
| 6. Monitoring | Pantau, tangani alert, perbaiki data salah | 25% |
| 7. Evolusi | Tambah kolom, ubah logika, naikkan volume | 10% |

- Tahap yang paling sering dilewati pemula adalah **Discovery**. Justru di situlah proyek data paling sering gagal: salah paham kebutuhan, pipeline jalan sempurna tapi tidak berguna.
- **Monitoring** memakan porsi terbesar (25%), lebih besar dari development.

### Pertanyaan Wajib Sebelum Membangun

- "Keputusan apa yang akan diambil dari data ini?"
- "Kalau data ini telat 1 hari, apa dampaknya?"
- "Seberapa akurat harus? 99% cukup, atau harus 100%?"
- "Siapa lagi yang akan pakai data ini?"
- "Kalau angkanya beda dengan laporan lama, mana yang benar?"

Tanyakan "untuk apa?" sebelum "bagaimana?".

### Studi Kasus: Nama Kolom Berubah Tanpa Kabar

09.15 — analyst mengabarkan angka dashboard salah. Sumbernya benar, kodemu benar. Ternyata tim backend mengubah nama kolom `order_total` menjadi `total_amount` tanpa memberi tahu.

Yang harus dilakukan:

1. Konfirmasi ke tim backend.
2. Perbaiki pipeline dengan cepat.
3. Backfill data 3 hari yang gagal.
4. Jelaskan ke stakeholder kenapa terjadi.
5. Tambahkan alert agar perubahan skema tak lolos lagi.

Semua itu sambil mengerjakan tugas lain. Kamu adalah penjaga keandalan, bukan hanya pembangun.

### DE itu Role Lintas Tim

| Siapa | Yang mereka mau | Cara DE menghadapinya |
|---|---|---|
| Data Analyst | Tabel bersih, definisi konsisten | Diskusikan definisi metrik, jangan asal ikut |
| Product Manager | Data cepat, biaya murah | Negosiasi SLA dan prioritas |
| Backend Engineer | Jangan bebani DB produksi | Read replica / CDC, bukan query langsung |
| Data Scientist | Fitur lengkap & granular | Sediakan tabel detail, bukan agregat |
| Finance / Compliance | Audit trail, data aman | Logging, PII masking, retensi data |
| Vendor / Partner | Kirim data sesuai format | Bangun validasi skema otomatis |

Yang tidak diajarkan di kursus:

- Menolak dengan sopan itu skill wajib. Tidak semua permintaan data harus dikerjakan.
- "Untuk apa?" dulu, baru "bagaimana?". Sering yang dibutuhkan bukan yang diminta.
- Kabar buruk disampaikan lebih awal. Keterlambatan bisa ditoleransi, kejutan tidak.

### Skill yang Paling Sering Dipakai

1. **Monitoring** — setiap hari, tanpa kecuali.
2. **Debugging & membaca log** — setiap ada masalah.
3. **Komunikasi tertulis** — dokumentasi, update status, penjelasan ke stakeholder.
4. **Coding** — extract, otomasi, transformasi.
5. **Git & CI/CD** — setiap perubahan kode.
6. **Tools spesifik** — dbt, Airflow, cloud; bergantung perusahaan.

Peringkat 1–3 jauh lebih menentukan karier daripada menguasai 5 tools sekaligus.

### Ukuran Sukses Seorang DE

Bukan dari banyaknya kode yang ditulis, tetapi:

- **Data dipercaya** — tak ada lagi rapat yang diisi debat "angkanya beda".
- **Pipeline stabil** — sedikit alert palsu, sedikit insiden.
- **Stakeholder mandiri** — bisa menjawab pertanyaan sendiri pakai tabelmu.
- **Biaya terkendali** — query efisien, tak ada proses boros.
- **Rekan senang bekerja denganmu** — jelas, responsif, tidak menyembunyikan masalah.

> Data Engineering bukan karier yang glamor. Tidak ada yang memuji pipeline-mu saat semuanya normal. Tapi begitu ada masalah, semua orang sadar betapa pentingnya. Kalau kamu puas dengan "sistem berjalan lancar karena aku", role ini cocok.

---

## 04 — Role Data Engineer di Era AI

**Pesan inti:** AI menggeser pekerjaan DE dari "menulis kode" menjadi "menentukan apa yang benar". Pekerjaan mekanis hilang; tanggung jawab, judgment, dan keandalan naik.

### Apakah AI Menggantikan Data Engineer?

AI tidak menggantikan Data Engineer. AI menggantikan Data Engineer yang pekerjaannya hanya mengetik kode dari instruksi jelas.

**Analogi kalkulator:** kalkulator tidak menghapus profesi akuntan. Ia menghapus pekerjaan menghitung manual dan menaikkan standar profesinya. Yang tersingkir adalah yang pekerjaannya cuma menghitung.

Observasi tren:

- Lowongan DE tetap tinggi & bertumbuh, karena volume data dan jumlah sistem yang harus dihubungkan terus naik.
- Deskripsi kerja bergeser ke platform, reliability, governance, dan data untuk AI.
- Lowongan "buat ETL sederhana" menyusut, karena itu sudah bisa diotomasi.

### Apa yang AI Sudah Benar-Benar Gantikan

| Pekerjaan | Kenapa terkikis |
|---|---|
| Menulis boilerplate (`requests.get` + parsing JSON) | Cukup 1 prompt, hasilnya layak pakai |
| Menulis SQL standar (`SELECT`, `JOIN`, `GROUP BY`) | AI sangat kuat di SQL |
| Dokumentasi model dari struktur tabel | Cukup deskripsi + skema |
| Test dasar (`not_null`, `unique`) | Bisa di-generate otomatis |
| Migrasi kode antar library | Contoh: Pandas → Polars |
| Menjelaskan error message | Sering lebih cepat dari Googling |
| Regex & transformasi string | Hampir selalu benar |

**Kesimpulan:** semua yang kebutuhan & aturannya sudah jelas bisa dikerjakan AI. Kalau pekerjaanmu hanya menerjemahkan spesifikasi jelas menjadi kode, bagian itu sedang terkikis.

### Dari → Menjadi

| DE sebelumnya | DE sekarang & ke depan |
|---|---|
| Menulis kode ETL manual | Merancang pipeline, mengarahkan AI, lalu memverifikasi |
| "Saya bisa menulis 500 baris Python" | "Saya bisa memastikan data ini benar & dapat dipercaya" |
| Spesialisasi satu tools | Pemahaman sistem end-to-end |
| Bereaksi saat ada masalah | Merancang agar masalah terdeteksi sebelum user sadar |
| Teknis murni | Teknis + konteks bisnis + komunikasi |
| Bikin pipeline untuk laporan | Bikin pipeline untuk laporan dan untuk AI/LLM |

### Empat Arah Karier yang Sedang Tumbuh

- **AI / LLM Data Engineer** — menyiapkan data untuk training, fine-tuning, dan RAG: pipeline embedding, vector database, evaluasi kualitas.
- **Data Reliability Engineer** — observability, SLA, deteksi anomali data, dan pengurangan insiden.
- **Analytics Engineer + AI** — mempercepat pembuatan model dbt, tetap bertanggung jawab atas definisi metrik.
- **Data Governance Engineer** — lineage, kualitas, privasi, kepatuhan regulasi; makin ketat seiring AI diatur.

Permintaan data untuk AI justru menambah pekerjaan DE. Setiap proyek AI butuh data yang terkumpul, bersih, ter-update, dan bisa dilacak asalnya.

### Praktik Nyata Memakai AI

| Tugas | Cara pakai AI |
|---|---|
| Menulis kerangka pipeline | Minta draft, lalu perbaiki error handling & logging sendiri |
| Menulis SQL kompleks | Minta versi awal, verifikasi hasilnya dengan data nyata |
| Code review | Minta AI mencari edge case yang terlewat |
| Debugging | Tempel error + konteks, minta hipotesis, uji sendiri |
| Dokumentasi | Generate dari skema, sunting agar sesuai konteks tim |
| Belajar konsep baru | Minta penjelasan + analogi, lalu praktikkan |

**Aturan penting:** jangan pernah deploy kode yang kamu sendiri tidak paham. AI menulis 100 baris dan kamu tak bisa menjelaskannya? Itu utang yang dibayar saat insiden.

---

## Docker PostgreSQL Setup

Konfigurasi container database ada di file [`docker-compose.yml`](./docker-compose.yml) di folder ini:

```yaml
services:
  postgres:
    image: postgres:15-alpine
    environment:
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
    ports:
      - "5432:5432"
```

Jalankan di terminal dari folder `pertemuan-1`:

```bash
docker-compose up -d
```

Flag `-d` berarti container berjalan di background (detached mode). Untuk mematikannya: `docker-compose down`.

## Tugas

**Tugas 1:** coba eksplorasi tentang OLAP dan OLTP, lalu coba buat service dari Docker di lokal.
