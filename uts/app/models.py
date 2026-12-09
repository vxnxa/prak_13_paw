from sqlalchemy import CheckConstraint, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class Kategori(Base):
    """Satu baris tabel kategori; satu kategori punya banyak item."""

    __tablename__ = "kategori"

    id: Mapped[int] = mapped_column(primary_key=True)
    nama: Mapped[str] = mapped_column(String(50), unique=True)
    items: Mapped[list["Item"]] = relationship(back_populates="kategori")


class Item(Base):
    """Satu baris tabel item (satu alat laboratorium)."""

    __tablename__ = "item"
    __table_args__ = (
        CheckConstraint("jumlah >= 0", name="item_jumlah_nonnegatif"),
        CheckConstraint(
            "kondisi IN ('baik', 'rusak', 'perlu-servis')",
            name="item_kondisi_check",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    judul: Mapped[str] = mapped_column(String(100))
    kategori_id: Mapped[int] = mapped_column(ForeignKey("kategori.id"))
    kode_alat: Mapped[str] = mapped_column(String(20), unique=True)
    jumlah: Mapped[int]
    kondisi: Mapped[str] = mapped_column(String(12))
    kategori: Mapped[Kategori] = relationship(back_populates="items")
