# Analisis Kebutuhan — TransJakarta Service Analytics

Dokumen ini ditulis **sebelum** membangun pipeline. Isinya menjawab: data ini mau dipakai untuk apa, dan data seperti apa yang dibutuhkan analyst. Setiap keputusan teknis di folder ini (tabel, jadwal, test) berasal dari jawaban di bawah.

## 1. Pengguna dan tujuan

**Pengguna:** analyst perencanaan transportasi.

**Tujuan:** memahami jangkauan dan frekuensi layanan TransJakarta yang direncanakan, untuk melihat rute mana yang paling dan paling jarang dilayani, halte mana yang menjadi simpul, dan apa yang berubah ketika jadwal diperbarui.

## 2. Pertanyaan bisnis

| No | Pertanyaan |
|---|---|
| 1 | Berapa rute, halte, dan keberangkatan per jenis layanan? |
| 2 | Rute mana yang paling sering dan paling jarang lewat? Bagaimana di jam sibuk vs di luar jam sibuk, hari kerja vs akhir pekan? |
| 3 | Kapan setiap rute mulai dan selesai beroperasi? Rute mana yang masih jalan malam? |
| 4 | Halte mana yang menjadi simpul (dilayani paling banyak rute)? |
| 5 | Berapa panjang setiap rute, waktu tempuh ujung ke ujung, dan kecepatan terjadwalnya? |
| 6 | Bagaimana tarif per jenis layanan, dan berapa rute yang gratis? |
| 7 | Apa yang berubah antar versi feed (rute atau halte baru, dihapus, berubah)? |

## 3 & 4. Metrik, dimensi, dan grain tabel gold

| Tabel gold | Grain (1 baris = …) | Metrik utama | Menjawab |
|---|---|---|---|
| `mart_service_type_summary` | jenis layanan | jumlah rute, halte, keberangkatan per tipe hari, tarif min/maks, rute gratis | 1, 6 |
| `mart_route_summary` | rute | tarif, jumlah halte, panjang km, waktu tempuh, kecepatan, jam operasi, keberangkatan per tipe hari, jam tersibuk | 2, 3, 5, 6 |
| `mart_route_hourly_frequency` | rute × tipe hari × jam | jumlah keberangkatan | 2 |
| `mart_stop_connectivity` | halte induk | jumlah rute, jenis layanan, daftar rute, bus per hari kerja, koordinat | 4 |
| `mart_feed_changes` | objek (rute/halte) yang berubah antar dua versi | jenis perubahan dan detailnya | 7 |

Definisi yang disepakati:

- **Keberangkatan** = `ceil((end_time - start_time) / headway_secs)` untuk setiap baris `frequencies`. Trip yang tidak ada di `frequencies` dihitung satu kali.
- **Tipe hari**: Hari kerja diwakili hari Senin; Sabtu dan Minggu dihitung sendiri. Hanya service yang periode `calendar`-nya mencakup hari ini yang dihitung.
- **Halte induk**: platform (misalnya Blok M arah utara dan arah selatan) digabung ke halte induknya lewat `parent_station`.
- **Panjang rute**: panjang lintasan varian terpanjang, dari jarak antar titik `shapes`.
- **Tarif kosong** (NULL) berarti rute tidak punya aturan tarif di feed. Ini berbeda dengan tarif 0 (gratis).

## 5. Freshness

Feed hanya berubah sesekali (versi yang dipakai saat dokumen ini ditulis terbit 20 November 2026). Analyst cukup melihat jadwal yang berlaku, jadi pipeline cukup **mengecek setiap hari pukul 05:00 WIB** apakah ada versi baru.

## 6. Historis

Sumber resmi hanya menyediakan versi terbaru. Historis dikumpulkan sendiri: setiap versi baru disimpan di bronze dengan kolom `feed_version`, jadi perbandingan antar versi baru tersedia setelah pipeline memuat versi kedua.

## 7. Mengenal sumber data

| Hal | Nilai |
|---|---|
| Sumber | `https://gtfs.transjakarta.co.id/files/file_gtfs.zip` (PT Transportasi Jakarta) |
| Format | Zip berisi 13 file CSV (`.txt`) mengikuti standar GTFS |
| Akses | HTTP GET, tanpa API key |
| Ukuran | ± 2,5 MB; tabel terbesar `shapes.txt` (± 244 ribu baris) |
| Timezone | Asia/Jakarta |
| Format jam | Teks `HH:MM:SS`, boleh lebih dari 24 jam (misalnya `25:10:00`) |

Hal yang ditemukan saat memeriksa data:

- Jadwal ditulis sebagai satu template perjalanan per trip ditambah headway di `frequencies`, bukan daftar jam keberangkatan. Jumlah keberangkatan harus dihitung, tidak bisa dengan `count()` baris.
- 142 dari 235 rute yang beroperasi di hari kerja memakai headway yang sama sepanjang pukul 06:00–20:00, sehingga jam sibuk tidak terlihat untuk rute-rute itu.
- Tidak ada kolom wilayah (kota/kecamatan) di halte.
- Tidak ada data penumpang.

## 8. Strategi load

- Unduh zip, hitung SHA-256. `feed_version` = 12 karakter pertama hash.
- Kalau versi sudah ada di `bronze.raw_feed_versions`, berhenti (tidak ada yang berubah).
- Kalau belum ada, muat semua file ke `bronze.raw_<nama_file>` dengan semua kolom `String`, ditambah `feed_version` dan `loaded_at`.
- Sebelum insert, baris versi yang sama dihapus dulu, jadi run ulang tidak menggandakan data (idempotent).
- Baris di `raw_feed_versions` ditulis paling akhir, seperti tanda "commit". Kalau load gagal di tengah, run berikutnya mengulang versi itu.
- Kolom baru di versi feed berikutnya ditambahkan otomatis (`ADD COLUMN IF NOT EXISTS`).

## 9. Aturan kualitas data

| Aturan | Tingkat | Alasan |
|---|---|---|
| Id unik per versi (`route_id`, `stop_id`, `trip_id`, `trip_id + stop_sequence`) | error | Join akan menggandakan baris |
| Referensi valid di versi yang sama (trip → rute, trip → calendar, stop_times → trip/halte, frequencies → trip) | error | Baris tanpa pasangan hilang dari gold |
| Koordinat halte di dalam kotak Jabodetabek | error | Peta dan jarak jadi salah |
| Headway > 0 dan jam selesai > jam mulai | error | Jumlah keberangkatan jadi salah |
| Rute tanpa aturan tarif | warn | Temuan nyata: 3 rute Royaltrans (S12R, S14R, S31R) |
| Trip memakai service yang periodenya sudah lewat | warn | Trip itu tidak ikut dihitung |
| Setiap mart gold (kecuali `mart_feed_changes`) tidak kosong; jumlah baris bronze = silver | error (Dagster) | Mendeteksi data hilang di tengah jalan |

Temuan lain yang **tidak** dijadikan test, tapi wajib diketahui:

- Service `HJ` berakhir 31-12-2025 dan service `X` dari 2005, tetapi tidak dipakai trip mana pun.
- 326 nama halte dobel (misalnya platform arah berbeda). Join harus memakai `stop_id`, bukan nama.
- 70 halte memiliki `location_type` kosong; sesuai spesifikasi GTFS dianggap 0 (halte biasa).

## 10. Tanggung jawab tiap layer

| Layer | Isi | Aturan |
|---|---|---|
| Bronze | `raw_<file>` + `raw_feed_versions` | Salinan mentah, semua String, tidak ada perubahan isi |
| Silver | `stg_*` | Satu model per file GTFS: trim, ubah tipe, jam ke detik, halte ke halte induk, penjabaran keberangkatan |
| Gold | `mart_*` | Hanya versi feed terbaru (kecuali `mart_feed_changes`), siap dipakai analyst |

## 11. Orkestrasi

- `transjakarta_gtfs_elt_job`: `load_bronze → build_silver → build_gold → run_data_tests → validate_warehouse`. Kalau feed tidak berubah, `load_bronze` mengeluarkan output `no_change` dan langkah berikutnya otomatis dilewati.
- `transjakarta_transform_only_job`: membangun ulang silver dan gold dari bronze tanpa mengunduh (dipakai saat mengubah model dbt).
- Schedule `daily_feed_check_schedule`: setiap hari 05:00 WIB, default mati (nyalakan di UI).
- Retry 2 kali dengan jeda 10 detik untuk langkah yang bisa gagal karena jaringan atau database.

## 12. Penyajian

Dashboard di `http://localhost:28080` berisi ringkasan KPI, keberangkatan per jenis layanan, keberangkatan per jam, tabel rute, peta halte, 10 halte simpul, perubahan antar versi, dan keterbatasan data. Definisi setiap kolom gold ada di `dbt/models/gold/schema.yml`.

## Keterbatasan

- Ini jadwal rencana, bukan realisasi perjalanan bus.
- Jumlah keberangkatan adalah perkiraan dari headway.
- Tidak ada data penumpang dan tidak ada wilayah administratif.
