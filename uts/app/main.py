"""API inventaris laboratorium — Bagian 4 nomor 2 (P12), ditambah fitur
AI saran kategori (Praktikum 13 Bagian 4 nomor 2).

FastAPI + SQLAlchemy + Alembic untuk website UTS (tema Inventaris
Laboratorium). Basis data inventaris_124140013, port 8001 (P12) atau
8003 (salinan P13).

Jalankan:
    DATABASE_URL_UTS=<redacted>
    uvicorn uts.app.main:app --port 8001
"""

from typing import Annotated

import httpx
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from .database import get_db
from .llm import MODE, SISTEM_SARAN, SaranKategori, saran_tiruan, tanya_llm
from .models import Item, Kategori
from .schemas import ItemIn, ItemOut, KategoriOut, SaranKategoriIn, SaranKategoriOut

app = FastAPI(title="API Inventaris Laboratorium")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:4173", "http://localhost:4174", "http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DB = Annotated[Session, Depends(get_db)]


def ke_item_out(item: Item) -> ItemOut:
    return ItemOut(
        id=item.id,
        judul=item.judul,
        kategori=item.kategori.nama,
        kode_alat=item.kode_alat,
        jumlah=item.jumlah,
        kondisi=item.kondisi,
    )


def cari_atau_buat_kategori(db: Session, nama: str) -> Kategori:
    kategori = db.scalars(select(Kategori).where(Kategori.nama == nama)).first()
    if kategori is None:
        kategori = Kategori(nama=nama)
        db.add(kategori)
        db.flush()
    return kategori


@app.get("/")
def akar():
    return {"pesan": "API Inventaris Laboratorium berjalan"}


@app.get("/kategori", response_model=list[KategoriOut])
def daftar_kategori(db: DB):
    return db.scalars(select(Kategori).order_by(Kategori.nama)).all()


@app.get("/alat", response_model=list[ItemOut])
def daftar_alat(db: DB):
    items = db.scalars(
        select(Item).options(selectinload(Item.kategori)).order_by(Item.judul)
    ).all()
    return [ke_item_out(item) for item in items]


@app.get("/alat/{item_id}", response_model=ItemOut)
def satu_alat(item_id: int, db: DB):
    item = db.get(Item, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Alat tidak ditemukan")
    return ke_item_out(item)


@app.post("/alat", response_model=ItemOut, status_code=201)
def tambah_alat(data: ItemIn, db: DB):
    kategori = cari_atau_buat_kategori(db, data.kategori)
    baru = Item(
        judul=data.judul,
        kategori_id=kategori.id,
        kode_alat=data.kode_alat,
        jumlah=data.jumlah,
        kondisi=data.kondisi,
    )
    db.add(baru)
    db.commit()
    db.refresh(baru)
    return ke_item_out(baru)


@app.put("/alat/{item_id}", response_model=ItemOut)
def ubah_alat(item_id: int, data: ItemIn, db: DB):
    item = db.get(Item, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Alat tidak ditemukan")
    kategori = cari_atau_buat_kategori(db, data.kategori)
    item.judul = data.judul
    item.kategori_id = kategori.id
    item.kode_alat = data.kode_alat
    item.jumlah = data.jumlah
    item.kondisi = data.kondisi
    db.commit()
    db.refresh(item)
    return ke_item_out(item)


@app.delete("/alat/{item_id}", status_code=204)
def hapus_alat(item_id: int, db: DB):
    item = db.get(Item, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Alat tidak ditemukan")
    db.delete(item)
    db.commit()
    return None


@app.post("/saran-kategori", response_model=SaranKategoriOut)
async def saran_kategori(data: SaranKategoriIn):
    """Fitur AI Bagian 4: sarankan kategori alat dari judul + deskripsi.

    Klasifikasi teks ke satu dari empat kategori. Keluaran model
    divalidasi Pydantic; bila tidak sesuai format, balas 502. Bila
    layanan AI tidak bisa dihubungi, balas 503. Keyakinan rendah
    (< 0.6) bukan galat — halaman web menampilkannya sebagai peringatan
    supaya pengguna memeriksa sebelum memakai.
    """
    if MODE == "tiruan":
        return await saran_tiruan(data.judul, data.deskripsi)
    try:
        jawaban = await tanya_llm(
            SISTEM_SARAN, f"Judul: {data.judul}\nDeskripsi: {data.deskripsi}"
        )
    except httpx.HTTPError:
        raise HTTPException(503, "Layanan AI tidak tersedia. Coba lagi nanti.")
    try:
        return SaranKategori.model_validate_json(jawaban)
    except ValidationError:
        raise HTTPException(502, "Jawaban AI tidak sesuai format")
