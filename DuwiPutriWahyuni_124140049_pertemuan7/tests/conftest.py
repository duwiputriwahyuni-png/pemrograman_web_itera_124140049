"""Fixture pengujian: aplikasi Pyramid di atas SQLite sementara."""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from webtest import TestApp

from books_api import main
from books_api.models.category import Category
from books_api.models.meta import Base


@pytest.fixture()
def testapp(tmp_path):
    """Aplikasi uji dengan database SQLite baru untuk setiap test."""
    db_path = tmp_path / "testing.sqlite"
    settings = {"sqlalchemy.url": f"sqlite:///{db_path}"}

    engine = create_engine(settings["sqlalchemy.url"])
    Base.metadata.create_all(engine)

    # Seed satu kategori agar test buku punya category_id yang valid.
    session_factory = sessionmaker(bind=engine)
    with session_factory() as dbsession:
        dbsession.add(
            Category(name="Fiksi", description="Novel dan cerita fiksi.")
        )
        dbsession.commit()
    engine.dispose()

    app = main({}, **settings)
    return TestApp(app)


@pytest.fixture()
def category_id(testapp):
    """Id kategori hasil seed."""
    res = testapp.get("/api/v1/categories", status=200)
    return res.json[0]["id"]
