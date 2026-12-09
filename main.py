"""API Ringkas — Praktikum 13: AI pada Aplikasi Web.

Endpoint POST /ringkas menerima pengumuman kampus lalu membalas
Ringkasan terstruktur (maks 3 poin + kategori dari daftar). Model bahasa
selalu dipanggil dari server; kunci API hanya ada di .env, tidak pernah
dikirim ke browser. Mode tiruan (LLM_MODE=tiruan) membalas contoh tetap
dengan jeda buatan supaya tombol Batal di halaman web bisa diuji.
Mode sungguhan memanggil Ollama atau penyedia lain yang kompatibel
dengan format chat completions.
"""
import asyncio
import os
import time
from typing import Literal

import httpx
import psycopg
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, ValidationError

load_dotenv()
MODE = os.environ.get("LLM_MODE", "tiruan")
BASE = os.environ.get("LLM_BASE_URL", "http://localhost:11434/v1")
MODEL = os.environ.get("LLM_MODEL", "llama3.2")
KUNCI = os.environ.get("LLM_API_KEY", "")
# Jeda buatan mode tiruan (detik); 0 untuk pengujian otomatis.
JEDA_TIRUAN = float(os.environ.get("LLM_TIRUAN_JEDA", "6"))

app = FastAPI(title="API Ringkas")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:4173",
                   "http://localhost:5173"],
    allow_methods=["*"], allow_headers=["*"],
)

# A = 3 (digit terakhir NIM 124140013), jadi batas atas teks
# = 4000 + 100 * 3 = 4300 karakter.
MAKS_TEKS = 4000 + 100 * 3


class TeksIn(BaseModel):
    teks: str = Field(min_length=50, max_length=MAKS_TEKS)


class Ringkasan(BaseModel):
    poin: list[str] = Field(min_length=1, max_length=3)
    kategori: Literal["akademik", "kegiatan", "beasiswa", "lainnya"]


SISTEM = """Kamu meringkas pengumuman kampus untuk mahasiswa.
Balas HANYA JSON. JSON harus punya tepat dua kunci: poin dan kategori.
Kunci poin berisi daftar 1 sampai 3 kalimat. Kunci kategori berisi tepat
satu kata dari daftar ini: akademik, kegiatan, beasiswa, lainnya.
Contoh: {"poin": ["Pendaftaran beasiswa dibuka 1 sampai 15 Januari 2027."], "kategori": "beasiswa"}.
Jangan menambah fakta."""


async def tanya_llm(sistem: str, isi: str) -> str:
    """Kirim satu pertanyaan ke model lewat format chat completions."""
    headers = {"Authorization": f"Bearer {KUNCI}"} if KUNCI else {}
    # trust_env=False: abaikan proxy sistem (no_proxy berisi [::1] yang
    # tidak bisa diparse httpx); model berjalan di localhost.
    async with httpx.AsyncClient(timeout=60, trust_env=False) as klien:
        jawaban = await klien.post(
            f"{BASE}/chat/completions",
            headers=headers,
            json={"model": MODEL, "messages": [
                {"role": "system", "content": sistem},
                {"role": "user", "content": isi},
            ], "response_format": {"type": "json_object"}},
        )
        jawaban.raise_for_status()
        return jawaban.json()["choices"][0]["message"]["content"]


@app.get("/")
def akar():
    return {"pesan": "API Ringkas berjalan"}


class UmpanBalikIn(BaseModel):
    berguna: bool


@app.post("/umpan-balik", status_code=201)
def umpan_balik(m: UmpanBalikIn):
    """Simpan umpan balik berguna/tidak berguna ke tabel PostgreSQL P12."""
    # psycopg memakai DSN libpq (postgresql://...), bukan awalan dialek
    # SQLAlchemy (postgresql+psycopg://...) dari .env.
    dsn = os.environ.get("DATABASE_URL_UTS", "").replace(
        "postgresql+psycopg://", "postgresql://"
    )
    try:
        with psycopg.connect(dsn) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO umpan_balik (berguna) VALUES (%s)", (m.berguna,)
                )
    except Exception:
        raise HTTPException(503, "Basis data umpan balik tidak tersedia.")
    return {"tersimpan": True, "berguna": m.berguna}


# Pembatas: 5 permintaan per menit per IP (pengayaan hands-on).
# Menyimpan waktu permintaan per alamat IP; yang lebih tua dari
# 60 detik dibuang sebelum dihitung.
_pemakaian: dict[str, list[float]] = {}


def batasi_permintaan(request: Request) -> None:
    ip = request.client.host if request.client else "tidak-diketahui"
    sekarang = time.time()
    waktu = [t for t in _pemakaian.get(ip, []) if sekarang - t < 60]
    if len(waktu) >= 5:
        raise HTTPException(429, "Terlalu banyak permintaan. Coba lagi sebentar lagi.")
    waktu.append(sekarang)
    _pemakaian[ip] = waktu


@app.post("/ringkas", response_model=Ringkasan)
async def ringkas(m: TeksIn, request: Request):
    batasi_permintaan(request)
    if MODE == "tiruan":
        # Jeda buatan supaya tombol Batal bisa diuji tanpa model sungguhan.
        await asyncio.sleep(JEDA_TIRUAN)
        return Ringkasan(
            poin=["Ini contoh ringkasan mode tiruan.",
                  "Aktifkan model sungguhan untuk meringkas teks ini."],
            kategori="lainnya",
        )
    try:
        jawaban = await tanya_llm(SISTEM, m.teks)
    except httpx.HTTPError:
        raise HTTPException(503, "Layanan AI tidak tersedia. Coba lagi nanti.")
    try:
        return Ringkasan.model_validate_json(jawaban)
    except ValidationError:
        raise HTTPException(502, "Jawaban AI tidak sesuai format")
