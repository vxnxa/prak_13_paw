# Bagian 1 — Machine Learning untuk Website UTS (Inventaris Laboratorium)

## Soal 1 — Dua fitur: mana yang cocok untuk ML, mana yang cukup aturan?

**Cocok untuk machine learning: saran kategori alat.**
Saat menambah alat, pengguna menulis judul bebas ("Multimeter Digital",
"Crimping Tool RJ45") dan aplikasi menyarankan satu dari empat kategori
(Alat Ukur, Jaringan, Elektronika, Komputer). Pemetaannya tidak bisa
ditulis sebagai daftar tetap: alat baru datang dengan kata-kata yang
bervariasi, dan model bisa menggeneralisasi dari contoh-contoh sebelumnya.
Aturan kata kunci akan terus bertambah dan tetap gagal untuk judul yang
tidak terduga.

**Cukup dengan aturan: pencarian dan filter koleksi.**
Mencari judul (cocok sebagian teks) dan memfilter menurut kategori adalah
pencocokan pasti: hasilnya deterministik, cepat, tanpa biaya, dan tidak
perlu model. Begitu juga validasi formulir (jumlah angka 0 atau lebih,
kondisi hanya boleh baik/rusak/perlu-servis) — aturannya sudah lengkap
dan tidak berubah.

## Soal 2 — Fitur ML: jenis tugas, masukan, keluaran

Fitur saran kategori adalah **klasifikasi teks**: model menerima teks
dan memilih satu label dari daftar yang sudah ditentukan.

- **Jenis tugas:** klasifikasi teks (text classification).
- **Masukan:** judul alat dan deskripsi singkatnya, misalnya
  judul "Multimeter Digital", deskripsi "alat untuk mengukur tegangan
  listrik".
- **Keluaran:** satu kategori dari daftar (Alat Ukur, Jaringan,
  Elektronika, Komputer) beserta angka keyakinan 0 sampai 1.

## Soal 3 — Yang ditampilkan bila keyakinan model rendah

Bila keyakinan di bawah 0,6, halaman Tambah menampilkan peringatan
"keyakinan rendah, periksa sebelum dipakai" di samping saran, lengkap
dengan label "Dibuat AI" dan angka keyakinannya. Saran tetap mengisi
pilihan kategori, tetapi pilihan itu masih bisa diubah, dan alat tidak
tersimpan sampai pengguna menekan Simpan. Jadi keyakinan rendah tidak
pernah membuat aplikasi menyimpan kategori yang salah secara diam-diam.
