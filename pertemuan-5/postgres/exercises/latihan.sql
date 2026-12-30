-- Latihan SQL - Bootcamp Data Engineering day 5
-- Tulis query-mu di bawah tiap soal. Kunci ada di exercises/kunci-jawaban.sql
-- Angka di kunci jawaban memakai data mini (python postgres/load_to_postgres.py).
SET search_path TO bootcamp;


-- ============================ LATIHAN 1 - KENALAN DENGAN DATABASE ============================

-- 1. Buka DBeaver, lalu buat koneksi ke database kelas
--    (host, port, nama database, user, dan password dari mentor).
-- 2. Buka schema bootcamp. Sebutkan 5 nama tabel yang kamu lihat.
-- 3. Klik tabel stocks. Kolom mana yang menyimpan jumlah stok? Kolom mana yang jadi primary key?
-- 4. Jawab singkat: PostgreSQL termasuk OLTP atau OLAP? Kenapa?



-- ============================ LATIHAN 2 - STRUKTUR DAN RELASI TABEL ============================

-- 1. Di tabel orders, kolom mana primary key-nya? Kolom mana saja foreign key ke entities?
-- 2. Pilih tipe data yang cocok untuk: jumlah stok, tanggal kedaluwarsa, dan nama fasilitas.
-- 3. Buat tabel latihan_material dengan kolom id (INT, primary key), name (TEXT, wajib diisi), dan unit (TEXT).

-- 4. Isi 2 baris ke latihan_material, cek dengan SELECT *, lalu hapus tabelnya dengan DROP TABLE.



-- ============================ LATIHAN 3 - SELECT DAN FILTER ============================

-- 1. Tampilkan fasilitas yang namanya diawali PKM, urutkan nama A-Z.

-- 2. Cari stok material 1000 dan activity 1 dengan qty 1 sampai 200.

-- 3. Cari order_items yang qty_approved-nya belum tersedia.

-- 4. Ambil dua pesanan nondeleted terbaru berdasarkan created_at dan id.



-- ============================ LATIHAN 4 - GROUP BY DAN HAVING ============================

-- 1. Hitung pesanan nondeleted per order_status_id.

-- 2. Hitung pesanan nondeleted per customer_id, lalu tampilkan pelanggan dengan lebih dari satu pesanan.

-- 3. Hitung saldo material 1000 pada activity 1 per entity_id.

-- 4. Mengapa WHERE SUM(qty_on_hand) > 200 tidak valid untuk agregasi langsung?



-- ============================ LATIHAN 5 - JOIN ============================

-- 1. Tampilkan id pesanan nondeleted dan nama fasilitas peminta (customer). Urutkan berdasarkan id pesanan.

-- 2. Tampilkan nama material dan qty_on_hand untuk semua baris stok. Urutkan berdasarkan id stok.

-- 3. Tampilkan id pesanan, nama customer, dan nama vendor untuk pesanan 202.

-- 4. Cari fasilitas yang tidak punya catatan stok sama sekali, pakai LEFT JOIN.



-- ============================ LATIHAN 6 - LAPORAN STOK DAN DISTRIBUSI ============================

-- 1. Tampilkan semua fasilitas beserta jumlah order nondeleted sebagai customer, termasuk nol.

-- 2. Hitung qty_sent material 1000 pada activity 1 per customer dari order nondeleted.
--    Tampilkan total minimal 200.

-- 3. Cari material yang tidak memiliki catatan stocks dengan NOT EXISTS.

-- 4. Tulis ulang soal 2 memakai CTE dan bandingkan hasilnya.



-- ============================ LATIHAN 7 - SQL INTEGRATION (PYTHON) ============================
-- Dikerjakan di Python, bukan di sini. Contoh lengkapnya ada di sql_integration.py.
-- 1. Buat engine ke database kelas, lalu tes koneksinya.
-- 2. Ambil saldo material 1000 per entity_id dengan pd.read_sql.
-- 3. Ulangi soal 2 untuk satu entity_id saja, nilainya dikirim lewat params.
-- 4. Tambahkan kolom label (Kosong / Tersedia), lalu simpan ke tabel stock_summary.
-- 5. Cek tabel baru itu dengan SELECT di DBeaver.
