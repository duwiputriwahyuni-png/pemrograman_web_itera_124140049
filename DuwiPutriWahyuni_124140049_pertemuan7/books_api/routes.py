"""Definisi route API."""


def includeme(config):
    config.add_route("home", "/")

    config.add_route("categories", "/api/v1/categories")
    config.add_route("category_detail", "/api/v1/categories/{id:\\d+}")

    config.add_route("books", "/api/v1/books")
    config.add_route("book_detail", "/api/v1/books/{id:\\d+}")

    # Preflight CORS untuk semua path (harus paling akhir).
    config.add_route("options", "/{path:.*}", request_method="OPTIONS")
