"""Tes endpoint AI saran kategori (mode tiruan, tanpa model dan tanpa DB)."""
import os

os.environ["LLM_MODE"] = "tiruan"
os.environ["LLM_TIRUAN_JEDA"] = "0"
os.environ.setdefault("DATABASE_URL_UTS", "postgresql+psycopg://postgres@/inventaris_124140013?host=/tmp/pgdata12")

import pytest
from fastapi.testclient import TestClient

from uts.app import llm
from uts.app.main import app


@pytest.fixture()
def klien():
    return TestClient(app)


def test_saran_alat_ukur(klien):
    r = klien.post("/saran-kategori", json={
        "judul": "Multimeter Digital",
        "deskripsi": "alat untuk mengukur tegangan listrik",
    })
    assert r.status_code == 200
    assert r.json()["kategori"] == "Alat Ukur"
    assert r.json()["keyakinan"] >= 0.6


def test_saran_jaringan(klien):
    r = klien.post("/saran-kategori", json={"judul": "Router Mikrotik"})
    assert r.status_code == 200
    assert r.json()["kategori"] == "Jaringan"


def test_saran_tidak_dikenal_keyakinan_rendah(klien):
    # Judul tanpa kata kunci: endpoint tetap membalas JSON valid,
    # tetapi dengan keyakinan rendah supaya UI menampilkan peringatan.
    r = klien.post("/saran-kategori", json={"judul": "Benda Aneh Sekali"})
    assert r.status_code == 200
    assert r.json()["keyakinan"] < 0.6


def test_judul_terlalu_pendek_422(klien):
    r = klien.post("/saran-kategori", json={"judul": "ab"})
    assert r.status_code == 422


def test_jawaban_model_tidak_valid_502(klien, monkeypatch):
    async def palsu(sistem, isi):
        return "bukan JSON"

    monkeypatch.setattr("uts.app.main.tanya_llm", palsu)
    monkeypatch.setattr("uts.app.main.MODE", "sungguhan")
    r = klien.post("/saran-kategori", json={"judul": "Multimeter Digital"})
    assert r.status_code == 502
