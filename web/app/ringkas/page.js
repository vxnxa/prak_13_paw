"use client";
// TODO 3: textarea, tombol Ringkas (mati saat memuat), teks status dengan perkiraan waktu,
//         tombol Batalkan (AbortController), hasil berlabel "Dibuat AI" yang bisa diedit, pesan galat untuk 502
import { useRef, useState } from "react";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8002";

export default function Ringkas() {
  const [teks, setTeks] = useState("");
  const [memuat, setMemuat] = useState(false);
  const [galat, setGalat] = useState("");
  const [kategori, setKategori] = useState("");
  const [hasil, setHasil] = useState("");
  const [umpanTerkirim, setUmpanTerkirim] = useState(false);
  const pengendali = useRef(null);

  async function ringkas() {
    setMemuat(true);
    setGalat("");
    setHasil("");
    setKategori("");
    setUmpanTerkirim(false);
    pengendali.current = new AbortController();
    try {
      const res = await fetch(`${API}/ringkas`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ teks }),
        signal: pengendali.current.signal,
      });
      if (!res.ok) throw new Error("gagal");
      const data = await res.json();
      setKategori(data.kategori);
      setHasil(data.poin.join("\n"));
    } catch (e) {
      // Pembatalan bukan galat: pengguna sengaja menekan Batalkan.
      if (e.name !== "AbortError") setGalat("Gagal meringkas. Coba lagi.");
    } finally {
      setMemuat(false);
    }
  }

  function batalkan() {
    pengendali.current?.abort();
  }

  async function kirimUmpanBalik(berguna) {
    await fetch(`${API}/umpan-balik`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ berguna }),
    });
    setUmpanTerkirim(true);
  }

  return (
    <main>
      <h1>Ringkas pengumuman</h1>
      <p>Pengumuman (50 sampai 4300 karakter)</p>
      <textarea
        value={teks}
        onChange={(e) => setTeks(e.target.value)}
        rows={6}
        style={{ width: "100%" }}
      />
      <p>{teks.length} karakter</p>
      <button onClick={ringkas} disabled={memuat || teks.length < 50}>
        Ringkas
      </button>{" "}
      {memuat && <button onClick={batalkan}>Batalkan</button>}
      {memuat && <p role="status">Meringkas, biasanya 5 sampai 15 detik.</p>}
      {galat && <p role="alert">{galat}</p>}
      {hasil && (
        <>
          <p>
            <strong>Dibuat AI — periksa sebelum dipakai.</strong>
          </p>
          <p>Kategori: {kategori}</p>
          <p>Hasil (bisa diedit)</p>
          <textarea
            value={hasil}
            onChange={(e) => setHasil(e.target.value)}
            rows={4}
            style={{ width: "100%" }}
          />
          <p>
            Apakah ringkasan ini berguna?{" "}
            <button onClick={() => kirimUmpanBalik(true)} disabled={umpanTerkirim}>
              Berguna
            </button>{" "}
            <button onClick={() => kirimUmpanBalik(false)} disabled={umpanTerkirim}>
              Tidak berguna
            </button>
          </p>
          {umpanTerkirim && <p>Terima kasih atas umpan baliknya.</p>}
        </>
      )}
    </main>
  );
}
