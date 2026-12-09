from pydantic import BaseModel, ConfigDict, Field
from typing import Literal


class SaranKategoriIn(BaseModel):
    """Masukan saran kategori: judul alat dan deskripsi singkat (opsional)."""

    judul: str = Field(min_length=3, max_length=100)
    deskripsi: str = Field(default="", max_length=500)


class SaranKategoriOut(BaseModel):
    kategori: Literal["Alat Ukur", "Jaringan", "Elektronika", "Komputer"]
    keyakinan: float = Field(ge=0, le=1)


class ItemIn(BaseModel):
    """Masukan alat. Kategori dikirim sebagai nama (sesuai formulir web),
    lalu API yang mencocokkannya ke tabel kategori."""

    judul: str = Field(min_length=3, max_length=100)
    kategori: str = Field(min_length=1, max_length=50)
    kode_alat: str = Field(min_length=1, max_length=20)
    jumlah: int = Field(ge=0)
    kondisi: str = Field(pattern=r"^(baik|rusak|perlu-servis)$")


class ItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    judul: str
    kategori: str
    kode_alat: str
    jumlah: int
    kondisi: str


class KategoriOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nama: str
