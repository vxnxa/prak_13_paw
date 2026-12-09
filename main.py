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
from typing import Literal

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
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
Balas HANYA JSON: {"poin": [maks 3 kalimat], "kategori": salah satu dari akademik, kegiatan, beasiswa, lainnya}.
Jangan menambah fakta."""


async def tanya_llm(sistem: str, isi: str) -> str:
    """Kirim satu pertanyaan ke model lewat format chat completions."""
    headers = {"Authorization": f"Bearer {KUNCI}"} if KUNCI else {}
    async with httpx.AsyncClient(timeout=60) as klien:
        jawaban = await klien.post(
            f"{BASE}/chat/completions",
            headers=headers,
            json={"model": MODEL, "messages": [
                {"role": "system", "content": sistem},
                {"role": "user", "content": isi},
            ]},
        )
        jawaban.raise_for_status()
        return jawaban.json()["choices"][0]["message"]["content"]


@app.get("/")
def akar():
    return {"pesan": "API Ringkas berjalan"}


@app.post("/ringkas", response_model=Ringkasan)
async def ringkas(m: TeksIn):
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
