-- Kunci jawaban latihan SQL - Bootcamp Data Engineering day 5
-- Hasil yang ditulis di komentar memakai data mini (python postgres/load_to_postgres.py).
-- Dengan data lengkap (--data lengkap), angkanya akan berbeda.
SET search_path TO bootcamp;


-- ============================ LATIHAN 1 ============================
-- 1. Koneksi berhasil kalau database kelas muncul di panel kiri DBeaver dan schema bootcamp bisa dibuka.
-- 2. Contohnya: entities, materials, stocks, orders, dan order_items. Daftar lengkapnya:
SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'bootcamp'
ORDER BY table_name;
-- 3. Jumlah stok ada di kolom qty_on_hand. Primary key-nya kolom id.
-- 4. OLTP, karena dipakai mencatat transaksi harian aplikasi, misalnya pesanan dan perubahan stok.


-- ============================ LATIHAN 2 ============================
-- 1. Primary key orders.id. Foreign key ke entities: customer_id dan vendor_id.
-- 2. Jumlah stok BIGINT, tanggal kedaluwarsa DATE, nama fasilitas TEXT.

-- 3. Create the table
CREATE TABLE latihan_material (
  id INT PRIMARY KEY,
  name TEXT NOT NULL,
  unit TEXT
);

-- 4. Fill, check, then drop
INSERT INTO latihan_material (id, name, unit)
VALUES (1, 'Vaksin A', 'dosis'),
       (2, 'Syringe', 'pcs');
SELECT * FROM latihan_material;   -- 2 rows
DROP TABLE latihan_material;


-- ============================ LATIHAN 3 ============================
-- 1. PKM Mawar, PKM Melati
SELECT name FROM entities
WHERE name LIKE 'PKM%' ORDER BY name;

-- 2. id 101 = 120, id 102 = 80
SELECT id, qty_on_hand FROM stocks
WHERE material_id = 1000 AND activity_id = 1
  AND qty_on_hand BETWEEN 1 AND 200
ORDER BY id;

-- 3. id 304 and 306
SELECT id FROM order_items
WHERE qty_approved IS NULL ORDER BY id;

-- 4. 203 ORD-203, 202 ORD-202
SELECT id, no_document
FROM orders
WHERE deleted_at IS NULL
ORDER BY created_at DESC, id DESC
LIMIT 2;


-- ============================ LATIHAN 4 ============================
-- 1. Draft (1) = 1, Dikirim (2) = 1, Diterima (3) = 2
SELECT order_status_id AS status, COUNT(*) AS total
FROM orders WHERE deleted_at IS NULL
GROUP BY order_status_id ORDER BY order_status_id;

-- 2. customer_id 3 = 3 orders
SELECT customer_id, COUNT(*) AS total
FROM orders WHERE deleted_at IS NULL
GROUP BY customer_id
HAVING COUNT(*) > 1
ORDER BY customer_id;

-- 3. entity_id 2 = 800, 3 = 200, 4 = 0
SELECT entity_id, SUM(qty_on_hand) AS total
FROM stocks
WHERE material_id = 1000 AND activity_id = 1
GROUP BY entity_id
ORDER BY entity_id;

-- 4. SUM(qty_on_hand) does not exist yet at the WHERE step of this query block.
--    To keep totals above 200, use: HAVING SUM(qty_on_hand) > 200


-- ============================ LATIHAN 5 ============================
-- 1. 201 PKM Melati, 202 PKM Mawar, 203 PKM Melati, 204 PKM Melati
SELECT o.id, e.name
FROM orders AS o
JOIN entities AS e ON e.id = o.customer_id
WHERE o.deleted_at IS NULL
ORDER BY o.id;

-- 2. Vaksin A 800, Vaksin A 120, Vaksin A 80, Vaksin A 0, Syringe 500
SELECT m.name, s.qty_on_hand
FROM stocks AS s
JOIN materials AS m ON m.id = s.material_id
ORDER BY s.id;

-- 3. id 202, customer PKM Mawar, vendor Dinkes Kab
SELECT o.id, c.name AS customer, v.name AS vendor
FROM orders AS o
JOIN entities AS c ON c.id = o.customer_id
JOIN entities AS v ON v.id = o.vendor_id
WHERE o.id = 202;

-- 4. id 1, Dinkes Prov
SELECT e.id, e.name
FROM entities AS e
LEFT JOIN stocks AS s ON s.entity_id = e.id
WHERE s.id IS NULL;


-- ============================ LATIHAN 6 ============================
-- 1. Dinkes Prov 0, Dinkes Kab 0, PKM Melati 3, PKM Mawar 1
SELECT e.name, COUNT(o.id) AS total
FROM entities AS e
LEFT JOIN orders AS o
  ON o.customer_id = e.id
 AND o.deleted_at IS NULL
GROUP BY e.id, e.name
ORDER BY e.id;

-- 2. PKM Melati 230
SELECT e.name, SUM(i.qty_sent) AS sent
FROM entities AS e
JOIN orders AS o ON o.customer_id = e.id
JOIN order_items AS i ON i.order_id = o.id
WHERE o.deleted_at IS NULL AND o.activity_id = 1
  AND i.material_id = 1000
GROUP BY e.id, e.name
HAVING SUM(i.qty_sent) >= 200
ORDER BY sent DESC, e.id;

-- 3. 1002 Safety box
SELECT m.id, m.name FROM materials AS m
WHERE NOT EXISTS (
  SELECT 1 FROM stocks AS s
  WHERE s.material_id = m.id
)
ORDER BY m.id;

-- 4. PKM Melati 230 (same result as question 2)
WITH sent_summary AS (
  SELECT o.customer_id, SUM(i.qty_sent) AS sent
  FROM orders AS o
  JOIN order_items AS i ON i.order_id = o.id
  WHERE o.deleted_at IS NULL AND o.activity_id = 1
    AND i.material_id = 1000
  GROUP BY o.customer_id
)
SELECT e.name, x.sent
FROM sent_summary AS x
JOIN entities AS e ON e.id = x.customer_id
WHERE x.sent >= 200
ORDER BY x.sent DESC, e.id;


-- ============================ BONUS ============================
-- Facility hierarchy with a self join: PKM Melati -> Dinkes Kab, PKM Mawar -> Dinkes Kab
SELECT e.name AS child, p.name AS parent
FROM entities AS e
LEFT JOIN entities AS p
  ON p.id = e.parent_entity_id
WHERE e.id IN (3, 4)
ORDER BY e.id;
