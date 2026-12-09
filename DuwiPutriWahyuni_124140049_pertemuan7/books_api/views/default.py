"""View halaman utama API."""

from pyramid.view import view_config


@view_config(route_name="home", renderer="json")
def home(request):
    """GET / — informasi singkat dan daftar endpoint."""
    return {
        "name": "BooksAPI",
        "description": (
            "REST API perpustakaan (Category & Book) dengan Pyramid, "
            "SQLAlchemy, Alembic, PostgreSQL, dan Marshmallow."
        ),
        "version": "1.0.0",
        "endpoints": {
            "categories": "/api/v1/categories",
            "category_detail": "/api/v1/categories/{id}",
            "books": "/api/v1/books",
            "book_detail": "/api/v1/books/{id}",
        },
    }
