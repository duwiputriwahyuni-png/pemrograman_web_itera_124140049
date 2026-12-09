"""Logika bisnis untuk entitas Book."""

from sqlalchemy import select
from sqlalchemy.orm import joinedload

from ..models.book import Book
from .category import CategoryService


class BookService:
    """Operasi CRUD buku dengan soft delete."""

    @staticmethod
    def get_all(dbsession):
        """Ambil semua buku aktif beserta kategorinya."""
        stmt = (
            select(Book)
            .options(joinedload(Book.category))
            .where(Book.is_active.is_(True))
            .order_by(Book.id)
        )
        return list(dbsession.scalars(stmt).unique().all())

    @staticmethod
    def get_by_id(dbsession, book_id):
        """Ambil buku aktif berdasarkan id, atau None."""
        stmt = (
            select(Book)
            .options(joinedload(Book.category))
            .where(Book.id == book_id, Book.is_active.is_(True))
        )
        return dbsession.scalars(stmt).first()

    @staticmethod
    def get_by_isbn(dbsession, isbn):
        """Ambil buku berdasarkan ISBN (termasuk yang nonaktif)."""
        stmt = select(Book).where(Book.isbn == isbn)
        return dbsession.scalars(stmt).first()

    @staticmethod
    def _ensure_category_exists(dbsession, category_id):
        category = CategoryService.get_by_id(dbsession, category_id)
        if category is None:
            raise ValueError(
                f"Kategori dengan id {category_id} tidak ditemukan."
            )
        return category

    @classmethod
    def create(cls, dbsession, data):
        """Buat buku baru; periksa ISBN unik dan kategori ada."""
        if cls.get_by_isbn(dbsession, data["isbn"]) is not None:
            raise ValueError(
                f"Buku dengan ISBN '{data['isbn']}' sudah ada."
            )
        cls._ensure_category_exists(dbsession, data["category_id"])
        book = Book(
            title=data["title"],
            author=data["author"],
            isbn=data["isbn"],
            price=data["price"],
            stock=data.get("stock", 0),
            category_id=data["category_id"],
        )
        dbsession.add(book)
        dbsession.flush()
        # Muat relasi kategori agar category_name bisa di-serialize.
        dbsession.refresh(book)
        return book

    @classmethod
    def update(cls, dbsession, book, data):
        """Perbarui buku (parsial); ISBN tidak dapat diubah."""
        if "category_id" in data:
            cls._ensure_category_exists(dbsession, data["category_id"])
        for field in ("title", "author", "price", "stock", "category_id"):
            if field in data:
                setattr(book, field, data[field])
        dbsession.flush()
        dbsession.refresh(book)
        return book

    @staticmethod
    def delete(dbsession, book):
        """Soft delete: tandai nonaktif, baris tetap ada di database."""
        book.is_active = False
        dbsession.flush()
        return book
