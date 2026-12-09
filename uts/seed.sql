-- Data awal inventaris — Bagian 4 nomor 1.
-- 10 alat dari koleksi.json aplikasi UTS (tema Inventaris Laboratorium).
-- Nilai kondisi di koleksi.json ("Baik", "Rusak", "Perlu servis")
-- dipetakan ke nilai formulir aplikasi ("baik", "rusak", "perlu-servis").
-- Jalankan: psql -d inventaris_124140013 -f uts/seed.sql

INSERT INTO kategori (nama) VALUES
    ('Alat Ukur'),
    ('Jaringan'),
    ('Elektronika'),
    ('Komputer');

INSERT INTO item (judul, kategori_id, kode_alat, jumlah, kondisi) VALUES
    ('Osiloskop Digital',   (SELECT id FROM kategori WHERE nama = 'Alat Ukur'),   'UKR-001',  5, 'perlu-servis'),
    ('Router Mikrotik',     (SELECT id FROM kategori WHERE nama = 'Jaringan'),    'JAR-001',  3, 'baik'),
    ('Proyektor',           (SELECT id FROM kategori WHERE nama = 'Elektronika'), 'EL-001',   5, 'baik'),
    ('LAN Tester',          (SELECT id FROM kategori WHERE nama = 'Alat Ukur'),   'UKR-002', 10, 'perlu-servis'),
    ('Power Supply',        (SELECT id FROM kategori WHERE nama = 'Elektronika'), 'EL-002',   8, 'rusak'),
    ('Switch 24 Port',      (SELECT id FROM kategori WHERE nama = 'Jaringan'),    'JAR-002',  3, 'rusak'),
    ('Multimeter Digital',  (SELECT id FROM kategori WHERE nama = 'Alat Ukur'),   'UKR-003',  5, 'baik'),
    ('Kabel UTP Cat6',      (SELECT id FROM kategori WHERE nama = 'Jaringan'),    'JAR-003', 20, 'baik'),
    ('Crimping Tool RJ45',  (SELECT id FROM kategori WHERE nama = 'Jaringan'),    'JAR-004', 10, 'baik'),
    ('Keyboard dan Mouse Set', (SELECT id FROM kategori WHERE nama = 'Komputer'), 'KOM-001',  6, 'baik');
