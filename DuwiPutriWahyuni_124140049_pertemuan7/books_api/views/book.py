"""View CRUD untuk entitas Book."""

from marshmallow import ValidationError
from pyramid.httpexceptions import HTTPBadRequest, HTTPNotFound
from pyramid.response import Response
from pyramid.view import view_config

from ..schemas.book import (
    BookCreateSchema,
    BookResponseSchema,
    BookUpdateSchema,
)
from ..services.book import BookService

create_schema = BookCreateSchema()
update_schema = BookUpdateSchema()
response_schema = BookResponseSchema()
response_list_schema = BookResponseSchema(many=True)


def _json_body(request):
    try:
        return request.json_body
    except ValueError:
        raise HTTPBadRequest(
            json_body={"error": "Body harus berupa JSON yang valid."}
        )


def _load_or_400(schema, data):
    try:
        return schema.load(data)
    except ValidationError as err:
        raise HTTPBadRequest(json_body={"errors": err.messages})


def _get_or_404(request):
    book_id = request.matchdict["id"]
    book = BookService.get_by_id(request.dbsession, book_id)
    if book is None:
        raise HTTPNotFound(
            json_body={"error": f"Buku dengan id {book_id} tidak ditemukan."}
        )
    return book


@view_config(route_name="books", request_method="GET", renderer="json")
def list_books(request):
    """GET /api/v1/books — daftar buku aktif beserta nama kategorinya."""
    books = BookService.get_all(request.dbsession)
    return response_list_schema.dump(books)


@view_config(route_name="books", request_method="POST", renderer="json")
def create_book(request):
    """POST /api/v1/books — buat buku baru (201)."""
    data = _load_or_400(create_schema, _json_body(request))
    try:
        book = BookService.create(request.dbsession, data)
    except ValueError as err:
        raise HTTPBadRequest(json_body={"error": str(err)})
    request.response.status = 201
    return response_schema.dump(book)


@view_config(
    route_name="book_detail", request_method="GET", renderer="json"
)
def get_book(request):
    """GET /api/v1/books/{id} — detail buku."""
    return response_schema.dump(_get_or_404(request))


@view_config(
    route_name="book_detail", request_method="PUT", renderer="json"
)
def update_book(request):
    """PUT /api/v1/books/{id} — perbarui buku (parsial, tanpa ISBN)."""
    book = _get_or_404(request)
    data = _load_or_400(update_schema, _json_body(request))
    try:
        book = BookService.update(request.dbsession, book, data)
    except ValueError as err:
        raise HTTPBadRequest(json_body={"error": str(err)})
    return response_schema.dump(book)


@view_config(route_name="book_detail", request_method="DELETE")
def delete_book(request):
    """DELETE /api/v1/books/{id} — soft delete (204)."""
    book = _get_or_404(request)
    BookService.delete(request.dbsession, book)
    return Response(status=204)
