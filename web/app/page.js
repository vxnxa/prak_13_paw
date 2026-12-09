import Link from "next/link";

export default function Beranda() {
  return (
    <main>
      <h1>API Ringkas</h1>
      <p>Ringkas pengumuman kampus menjadi maksimal tiga poin beserta kategorinya.</p>
      <p>
        <Link href="/ringkas">Buka halaman Ringkas</Link>
      </p>
    </main>
  );
}
