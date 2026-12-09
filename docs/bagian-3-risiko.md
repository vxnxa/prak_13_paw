# Bagian 3 soal 3 — Dua risiko terbesar fitur AI untuk tema UTS

Tema website UTS: Inventaris Laboratorium. Fitur AI-nya: saran kategori
alat dari judul dan deskripsi.

## Risiko 1 — Saran kategori salah, disampaikan dengan yakin

Model bisa mengklasifikasi alat baru ke kategori yang salah, misalnya
alat dengan nama yang ambigu. Kalau saran itu langsung tersimpan, data
inventaris jadi kacau dan sulit dilacak.

Pengendalian: keluaran model divalidasi Pydantic ke satu dari empat
kategori beserta angka keyakinan; angka keyakinan ditampilkan; bila di
bawah 0,6 muncul peringatan "keyakinan rendah, periksa sebelum dipakai";
hasil berlabel "Dibuat AI"; saran hanya mengisi pilihan kategori yang
masih bisa diubah; alat baru hanya tersimpan bila pengguna menekan
Simpan. Keputusan akhir tetap di tangan manusia.

## Risiko 2 — Kunci bocor, data pribadi terkirim, biaya membengkak

Kunci API yang tertulis di kode frontend terkirim ke setiap browser dan
bisa dipakai orang lain atas biaya pemiliknya. Judul alat yang dikirim
ke model juga bisa tanpa sengaja membawa data pribadi, dan tanpa batas
satu orang bisa menekan tombol ratusan kali.

Pengendalian: model hanya dipanggil dari FastAPI, kunci hanya ada di
`.env` dan tidak pernah masuk repo atau tangkapan layar; yang dikirim
ke model hanya judul dan deskripsi alat, tanpa NIM, nilai, atau kontak;
endpoint dibatasi 5 permintaan per menit per IP (lebih dari itu dibalas
429); tombol Ringkas mati saat memuat dan ada tombol Batal.
