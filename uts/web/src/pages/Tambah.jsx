import { useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import useKoleksi from '../hooks/useKoleksi.js'
import './Tambah.css'

const AWAL = { judul: '', kategori: 'Alat Ukur', kodeAlat: '', jumlah: 0, kondisi: 'baik' }
const API_ALAT = import.meta.env.VITE_API_URL || 'http://localhost:8001'

// Fitur AI Bagian 4: tombol "Sarankan kategori (AI)" memanggil
// POST /saran-kategori, lalu mengisi pilihan kategori. Hasilnya
// berlabel Dibuat AI, bisa diubah sebelum disimpan, dan bisa dibatalkan.
export default function Tambah() {
  const { tambah } = useKoleksi()
  const navigate = useNavigate()
  const [form, setForm] = useState(AWAL)
  const [galat, setGalat] = useState('')
  const [deskripsi, setDeskripsi] = useState('')
  const [memuatSaran, setMemuatSaran] = useState(false)
  const [saran, setSaran] = useState(null)
  const [galatSaran, setGalatSaran] = useState('')
  const kendali = useRef(null)

  const ubah = (e) => setForm({ ...form, [e.target.name]: e.target.value })

  const sarankanKategori = async () => {
    kendali.current = new AbortController()
    setMemuatSaran(true)
    setGalatSaran('')
    setSaran(null)
    try {
      const r = await fetch(`${API_ALAT}/saran-kategori`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ judul: form.judul.trim(), deskripsi }),
        signal: kendali.current.signal,
      })
      if (!r.ok) throw new Error(String(r.status))
      const data = await r.json()
      setSaran(data)
      setForm((f) => ({ ...f, kategori: data.kategori }))
    } catch (e) {
      if (e.name === 'AbortError') return
      setGalatSaran('Gagal meminta saran kategori. Coba lagi.')
    } finally {
      setMemuatSaran(false)
    }
  }

  const batalkanSaran = () => kendali.current?.abort()

  const simpan = async (e) => {
    e.preventDefault()
    if (form.judul.trim().length < 3) {
      setGalat('Judul wajib diisi.')
      return
    }
    if (Number(form.jumlah) < 0 || Number.isNaN(Number(form.jumlah))) {
      setGalat('Jumlah harus angka 0 atau lebih.')
      return
    }
    try {
      await tambah({ ...form, judul: form.judul.trim(), kodeAlat: form.kodeAlat.trim(), jumlah: Number(form.jumlah) })
      navigate('/koleksi')
    } catch (err) {
      setGalat(err.message)
    }
  }

  return (
    <form className="formulir" onSubmit={simpan} noValidate>
      <h1>Tambah Barang</h1>

      <label htmlFor="judul">Judul</label>
      <input id="judul" name="judul" value={form.judul} onChange={ubah} />
      {galat && <p role="alert">{galat}</p>}

      <label htmlFor="deskripsi">Deskripsi singkat (untuk saran AI)</label>
      <input
        id="deskripsi"
        name="deskripsi"
        value={deskripsi}
        onChange={(e) => setDeskripsi(e.target.value)}
        placeholder="Contoh: alat untuk mengukur tegangan listrik"
      />

      <button type="button" onClick={sarankanKategori} disabled={memuatSaran || form.judul.trim().length < 3}>
        Sarankan kategori (AI)
      </button>{' '}
      {memuatSaran && <button type="button" onClick={batalkanSaran}>Batalkan</button>}
      {memuatSaran && <p role="status">Meminta saran kategori, biasanya beberapa detik.</p>}
      {galatSaran && <p role="alert">{galatSaran}</p>}
      {saran && (
        <p>
          <strong>Dibuat AI</strong> — saran kategori: {saran.kategori}
          {` (keyakinan ${Math.round(saran.keyakinan * 100)}%)`}
          {saran.keyakinan < 0.6 && ' — keyakinan rendah, periksa sebelum dipakai.'}
          {' '}Kategori di bawah ini masih bisa diubah.
        </p>
      )}

      <label htmlFor="kategori">Kategori</label>
      <select id="kategori" name="kategori" value={form.kategori} onChange={ubah}>
        <option>Alat Ukur</option>
        <option>Jaringan</option>
        <option>Elektronika</option>
        <option>Komputer</option>
      </select>

      <label htmlFor="kodeAlat">Kode Alat</label>
      <input id="kodeAlat" name="kodeAlat" value={form.kodeAlat} onChange={ubah} />

      <label htmlFor="jumlah">Jumlah</label>
      <input id="jumlah" name="jumlah" type="number" value={form.jumlah} onChange={ubah} />

      <label htmlFor="kondisi">Kondisi</label>
      <select id="kondisi" name="kondisi" value={form.kondisi} onChange={ubah}>
        <option value="baik">Baik</option>
        <option value="rusak">Rusak</option>
        <option value="perlu-servis">Perlu servis</option>
      </select>

      <button type="submit">Simpan</button>
    </form>
  )
}
