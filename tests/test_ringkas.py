"""Tes API Ringkas (mode tiruan, tanpa model sungguhan)."""
import os

os.environ["LLM_MODE"] = "tiruan"
os.environ["LLM_TIRUAN_JEDA"] = "0"

import pytest
from fastapi.testclient import TestClient

import main

TEKS_PANJANG = (
    "Pengumuman: ITERA membuka pendaftaran beasiswa prestasi semester genap "
    "bagi mahasiswa aktif. Pendaftaran dibuka 1 sampai 15 Januari 2027 lewat "
    "portal akademik. Syaratnya IPK minimal 3,25 dan tidak sedang menerima "
    "beasiswa lain."
)


@pytest.fixture()
def klien():
    return TestClient(main.app)


def test_akar(klien):
    r = klien.get("/")
    assert r.status_code == 200
    assert r.json() == {"pesan": "API Ringkas berjalan"}


def test_ringkas_mode_tiruan(klien):
    r = klien.post("/ringkas", json={"teks": TEKS_PANJANG})
    assert r.status_code == 200
    data = r.json()
    assert 1 <= len(data["poin"]) <= 3
    assert data["kategori"] in ("akademik", "kegiatan", "beasiswa", "lainnya")


def test_teks_terlalu_pendek_422(klien):
    # 422 dari validasi Pydantic di TeksIn (min 50 karakter).
    r = klien.post("/ringkas", json={"teks": "terlalu pendek"})
    assert r.status_code == 422


def test_teks_terlalu_panjang_422(klien):
    # Batas atas untuk A=3 adalah 4000 + 100*3 = 4300 karakter.
    r = klien.post("/ringkas", json={"teks": "x" * 4301})
    assert r.status_code == 422


