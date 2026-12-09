# Bagian 3 soal 2 — Pengujian pesan galat

## Server FastAPI dimatikan saat menunggu

Saya menjalankan halaman Ringkas, mengisi pengumuman, menekan Ringkas,
lalu mematikan server FastAPI selagi permintaan masih berjalan. Halaman
menampilkan pesan galat "Gagal meringkas. Coba lagi." (role="alert"),
bukan halaman kosong dan bukan pesan teknis. Tombol Ringkas kembali
aktif sehingga pengguna bisa mencoba lagi setelah server dinyalakan.

## Tombol Batal

Dengan jeda buatan 6 detik di mode tiruan, saya menekan Ringkas lalu
Batalkan. Permintaan fetch dibatalkan lewat AbortController dan tidak
ada pesan galat yang muncul — pembatalan bukan kegagalan. Tombol
Ringkas kembali aktif.
