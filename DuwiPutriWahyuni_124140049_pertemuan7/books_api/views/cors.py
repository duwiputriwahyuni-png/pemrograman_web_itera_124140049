"""Dukungan CORS agar API bisa dipanggil dari frontend lain origin."""

from pyramid.events import NewResponse
from pyramid.response import Response
from pyramid.view import view_config


def add_cors_headers(event):
    """Tambahkan header CORS pada setiap respons."""
    response = event.response
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = (
        "GET, POST, PUT, DELETE, OPTIONS"
    )
    response.headers["Access-Control-Allow-Headers"] = (
        "Content-Type, Authorization"
    )


@view_config(route_name="options")
def options_view(request):
    """Jawab preflight request OPTIONS dengan 204."""
    return Response(status=204)


def includeme(config):
    # View OPTIONS didaftarkan lewat config.scan(".views") di main().
    config.add_subscriber(add_cors_headers, NewResponse)
