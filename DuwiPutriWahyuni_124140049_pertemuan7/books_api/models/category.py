"""Model Category (kategori buku)."""

from datetime import datetime

from sqlalchemy import Boolean, DateTime, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .meta import Base


class Category(Base):
    """Kategori buku, misalnya Fiksi, Sains, atau Sejarah.

    Satu kategori dapat memiliki banyak buku (relasi one-to-many
    ke :class:`books_api.models.book.Book`).
    """

    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default="true"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    # Relasi dua arah: Category.books <-> Book.category
    books: Mapped[list["Book"]] = relationship(
        "Book", back_populates="category"
    )

    def __repr__(self) -> str:  # pragma: no cover - bantuan debug
        return f"<Category id={self.id} name={self.name!r}>"
