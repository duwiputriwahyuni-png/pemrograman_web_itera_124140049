"""BooksAPI — REST API perpustakaan berbasis Pyramid."""

from dotenv import load_dotenv
from pyramid.config import Configurator


def main(global_config, **settings):
    """Entry point aplikasi WSGI (dipanggil pserve/WebTest)."""
    # Muat .env bila ada; variabel yang sudah ada di environment
    # tidak ditimpa. URL SQLite untuk testing juga tidak ditimpa
    # (lihat books_api.models.get_database_url).
    load_dotenv()

    # Transaction manager eksplisit per-request (request.tm), harus
    # ditetapkan sebelum pyramid_tm dimuat.
    settings.setdefault("tm.manager_hook", "pyramid_tm.explicit_manager")

    with Configurator(settings=settings) as config:
        config.include("pyramid_tm")
        config.include(".models")
        config.include(".routes")
        config.include(".views.cors")
        config.scan(".views")
    return config.make_wsgi_app()
