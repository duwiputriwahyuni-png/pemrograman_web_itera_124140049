"""Inisialisasi database: buat tabel dan isi data contoh (seed).

Penggunaan:
    initialize_books_api_db development.ini

Skrip ini aman dijalankan berulang: kategori/buku yang sudah ada
(berdasarkan nama/ISBN) tidak dibuat lagi.
"""

import argparse
import sys
from decimal import Decimal

from dotenv import load_dotenv
from pyramid.paster import get_appsettings, setup_logging
from sqlalchemy import select
from sqlalchemy.orm import sessionmaker

from ..models import get_engine
from ..models.book import Book
from ..models.category import Category
from ..models.meta import Base

SEED_CATEGORIES = [
    {"name": "Fiksi", "description": "Novel dan cerita fiksi."},
    {"name": "Pemrograman", "description": "Buku teknis pemrograman."},
]

SEED_BOOKS = [
    {
        "title": "Laskar Pelangi",
        "author": "Andrea Hirata",
        "isbn": "9789793062792",
        "price": Decimal("95000.00"),
        "stock": 12,
        "category": "Fiksi",
    },
    {
        "title": "Bumi Manusia",
        "author": "Pramoedya Ananta Toer",
        "isbn": "9789799731231",
        "price": Decimal("125000.00"),
        "stock": 7,
        "category": "Fiksi",
    },
    {
        "title": "Python untuk Pemula",
        "author": "Duwi Putri Wahyuni",
        "isbn": "9786020000001",
        "price": Decimal("150000.00"),
        "stock": 20,
        "category": "Pemrograman",
    },
]


def seed(dbsession):
    """Isi data contoh; kembalikan jumlah baris baru."""
    created = 0
    categories = {}
    for data in SEED_CATEGORIES:
        category = dbsession.scalars(
            select(Category).where(Category.name == data["name"])
        ).first()
        if category is None:
            category = Category(**data)
            dbsession.add(category)
            dbsession.flush()
            created += 1
        categories[data["name"]] = category

    for data in SEED_BOOKS:
        book = dbsession.scalars(
            select(Book).where(Book.isbn == data["isbn"])
        ).first()
        if book is None:
            dbsession.add(
                Book(
                    title=data["title"],
                    author=data["author"],
                    isbn=data["isbn"],
                    price=data["price"],
                    stock=data["stock"],
                    category_id=categories[data["category"]].id,
                )
            )
            created += 1
    return created


def main(argv=sys.argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "config_uri", help="Berkas konfigurasi, mis. development.ini"
    )
    args = parser.parse_args(argv[1:])

    load_dotenv()
    setup_logging(args.config_uri)
    settings = get_appsettings(args.config_uri)

    engine = get_engine(settings)
    Base.metadata.create_all(engine)

    session_factory = sessionmaker(bind=engine)
    with session_factory() as dbsession:
        created = seed(dbsession)
        dbsession.commit()

    print(f"Database terinisialisasi. {created} baris data contoh dibuat.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
