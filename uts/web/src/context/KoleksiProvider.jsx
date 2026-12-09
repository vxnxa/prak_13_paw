import { useCallback, useEffect, useState } from 'react'
import { KoleksiContext } from './koleksiContext.js'

// Website UTS sekarang memakai fetch ke API inventaris, bukan lagi
// koleksi.json dan localStorage (Bagian 4 nomor 3). Alamat API diatur
// lewat VITE_API_URL, bawaannya http://localhost:8001.
const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8001'

export function KoleksiProvider({ children }) {
  const [items, setItems] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const muatUlang = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const res = await fetch(`${API_URL}/alat`)
      if (!res.ok) throw new Error(`Gagal memuat data (status ${res.status})`)
      setItems(await res.json())
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    muatUlang()
  }, [muatUlang])

  const tambah = async (item) => {
    const res = await fetch(`${API_URL}/alat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(item),
    })
    if (!res.ok) throw new Error(`Gagal menambah alat (status ${res.status})`)
    await muatUlang()
  }

  const hapus = async (id) => {
    const res = await fetch(`${API_URL}/alat/${id}`, { method: 'DELETE' })
    if (!res.ok && res.status !== 204) {
      throw new Error(`Gagal menghapus alat (status ${res.status})`)
    }
    await muatUlang()
  }

  return (
    <KoleksiContext.Provider value={{ items, loading, error, tambah, hapus, muatUlang }}>
      {children}
    </KoleksiContext.Provider>
  )
}
