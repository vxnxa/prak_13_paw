-- Skema inventaris laboratorium — Bagian 4 nomor 1.
-- Basis data: inventaris_124140013
-- Jalankan: psql -d inventaris_124140013 -f uts/schema.sql
-- Satu kategori punya banyak item (alat); satu item hanya punya satu
-- kategori. Kategori disimpan di tabel sendiri supaya daftarnya
-- konsisten dan bisa dipakai ulang (di aplikasi UTS sebelumnya kategori
-- hanya teks di dalam item).

CREATE TABLE kategori (
    id   SERIAL PRIMARY KEY,
    nama VARCHAR(50) UNIQUE NOT NULL
);

CREATE TABLE item (
    id         SERIAL PRIMARY KEY,
    judul      VARCHAR(100) NOT NULL,
    kategori_id INT NOT NULL REFERENCES kategori (id) ON DELETE RESTRICT,
    kode_alat  VARCHAR(20) UNIQUE NOT NULL,
    jumlah     INT NOT NULL CHECK (jumlah >= 0),
    kondisi    VARCHAR(12) NOT NULL
               CHECK (kondisi IN ('baik', 'rusak', 'perlu-servis'))
);
