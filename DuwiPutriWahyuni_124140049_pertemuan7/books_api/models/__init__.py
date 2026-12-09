"""Paket model: engine, session factory, dan integrasi Pyramid."""

import os

import zope.sqlalchemy
from sqlalchemy import engine_from_config
from sqlalchemy.orm import sessionmaker

# Impor model agar terdaftar pada metadata (dipakai Alembic & create_all).
from .book import Book  # noqa: F401
from .category import Category  # noqa: F401
from .meta import Base, metadata  # noqa: F401


def get_database_url(settings):
    """Tentukan URL database yang dipakai.

    Aturan:
    - Jika ``sqlalchemy.url`` pada berkas .ini adalah SQLite (dipakai
      untuk pengujian), URL itu yang dipakai dan ``DATABASE_URL``
      dari .env tidak menimpanya.
    - Selain itu, ``DATABASE_URL`` dari environment/.env didahulukan
      agar kredensial PostgreSQL tidak ditulis di berkas .ini.
    """
    url = settings.get("sqlalchemy.url", "")
    if url.startswith("sqlite"):
        return url
    return os.environ.get("DATABASE_URL") or url


def get_engine(settings, prefix="sqlalchemy."):
    """Buat engine SQLAlchemy dari settings Pyramid."""
    values = dict(settings)
    values[prefix + "url"] = get_database_url(settings)
    return engine_from_config(values, prefix)


def get_session_factory(engine):
    """Buat session factory.

    Session baru didaftarkan ke transaction manager per-request di
    :func:`get_tm_session`, bukan di factory, agar tidak terikat ke
    transaction manager thread-local.
    """
    return sessionmaker(bind=engine)


def get_tm_session(session_factory, transaction_manager):
    """Buat session yang ikut serta dalam transaksi request."""
    dbsession = session_factory()
    zope.sqlalchemy.register(dbsession, transaction_manager=transaction_manager)
    return dbsession


def includeme(config):
    """Daftarkan ``request.dbsession`` pada aplikasi Pyramid."""
    settings = config.get_settings()
    settings["tm.manager_hook"] = "pyramid_tm.explicit_manager"

    engine = get_engine(settings)
    session_factory = get_session_factory(engine)
    config.registry["dbsession_factory"] = session_factory

    def dbsession(request):
        return get_tm_session(session_factory, request.tm)

    config.add_request_method(dbsession, "dbsession", reify=True)
