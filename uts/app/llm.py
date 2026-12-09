"""Klien model bahasa untuk fitur AI inventaris (Bagian 4).

Pola yang sama seperti API Ringkas di main.py: model dipanggil dari
server, kunci hanya di .env, jawaban model divalidasi Pydantic sebelum
dipakai. Mode tiruan memakai aturan kata kunci dengan jeda buatan.
"""
import asyncio
import os
from typing import Literal

import httpx
from dotenv import load_dotenv
from pydantic import BaseModel, Field

load_dotenv()
MODE = os.environ.get("LLM_MODE", "tiruan")
BASE = os.environ.get("LLM_BASE_URL", "http://localhost:11434/v1")
MODEL = os.environ.get("LLM_MODEL", "llama3.2")
KUNCI = os.environ.get("LLM_API_KEY", "")
JEDA_TIRUAN = float(os.environ.get("LLM_TIRUAN_JEDA", "3"))

KATEGORI = Literal["Alat Ukur", "Jaringan", "Elektronika", "Komputer"]


class SaranKategori(BaseModel):
    kategori: KATEGORI
    keyakinan: float = Field(ge=0, le=1)


SISTEM_SARAN = """Kamu mengklasifikasi alat laboratorium ke satu kategori.
Balas HANYA JSON. JSON harus punya tepat dua kunci: kategori dan keyakinan.
Kunci kategori berisi tepat satu dari: Alat Ukur, Jaringan, Elektronika, Komputer.
Kunci keyakinan berisi angka 0 sampai 1.
Contoh: {"kategori": "Alat Ukur", "keyakinan": 0.9}.
Jangan menambah fakta."""


async def tanya_llm(sistem: str, isi: str) -> str:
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


# Aturan kata kunci mode tiruan: (kata kunci, kategori, keyakinan).
_ATURAN = [
    (("osiloskop", "multimeter", "tester", "ukur", "termometer", "avometer"), "Alat Ukur", 0.9),
    (("router", "switch", "kabel", "crimping", "jaringan", "lan", "modem", "access point"), "Jaringan", 0.9),
    (("proyektor", "power supply", "catu daya", "resistor", "kapasitor", "solder", "elektronika"), "Elektronika", 0.9),
    (("keyboard", "mouse", "monitor", "laptop", "komputer", "printer", "cpu"), "Komputer", 0.9),
]


async def saran_tiruan(judul: str, deskripsi: str) -> SaranKategori:
    """Saran berbasis aturan kata kunci, dengan jeda buatan."""
    await asyncio.sleep(JEDA_TIRUAN)
    teks = f"{judul} {deskripsi}".lower()
    for kata_kunci, kategori, keyakinan in _ATURAN:
        if any(k in teks for k in kata_kunci):
            return SaranKategori(kategori=kategori, keyakinan=keyakinan)
    # Tidak ada kata kunci yang cocok: akui keyakinan rendah.
    return SaranKategori(kategori="Alat Ukur", keyakinan=0.35)
