"""View CRUD untuk entitas Category."""

from marshmallow import ValidationError
from pyramid.httpexceptions import HTTPBadRequest, HTTPNotFound
from pyramid.response import Response
from pyramid.view import view_config

from ..schemas.category import (
    CategoryCreateSchema,
    CategoryResponseSchema,
    CategoryUpdateSchema,
)
from ..services.category import CategoryService

create_schema = CategoryCreateSchema()
update_schema = CategoryUpdateSchema()
response_schema = CategoryResponseSchema()
response_list_schema = CategoryResponseSchema(many=True)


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
    category_id = request.matchdict["id"]
    category = CategoryService.get_by_id(request.dbsession, category_id)
    if category is None:
        raise HTTPNotFound(
            json_body={
                "error": f"Kategori dengan id {category_id} tidak ditemukan."
            }
        )
    return category


@view_config(
    route_name="categories", request_method="GET", renderer="json"
)
def list_categories(request):
    """GET /api/v1/categories — daftar kategori aktif."""
    categories = CategoryService.get_all(request.dbsession)
    return response_list_schema.dump(categories)


@view_config(
    route_name="categories", request_method="POST", renderer="json"
)
def create_category(request):
    """POST /api/v1/categories — buat kategori baru (201)."""
    data = _load_or_400(create_schema, _json_body(request))
    try:
        category = CategoryService.create(request.dbsession, data)
    except ValueError as err:
        raise HTTPBadRequest(json_body={"error": str(err)})
    request.response.status = 201
    return response_schema.dump(category)


@view_config(
    route_name="category_detail", request_method="GET", renderer="json"
)
def get_category(request):
    """GET /api/v1/categories/{id} — detail kategori."""
    return response_schema.dump(_get_or_404(request))


@view_config(
    route_name="category_detail", request_method="PUT", renderer="json"
)
def update_category(request):
    """PUT /api/v1/categories/{id} — perbarui kategori (parsial)."""
    category = _get_or_404(request)
    data = _load_or_400(update_schema, _json_body(request))
    try:
        category = CategoryService.update(request.dbsession, category, data)
    except ValueError as err:
        raise HTTPBadRequest(json_body={"error": str(err)})
    return response_schema.dump(category)


@view_config(route_name="category_detail", request_method="DELETE")
def delete_category(request):
    """DELETE /api/v1/categories/{id} — soft delete (204)."""
    category = _get_or_404(request)
    CategoryService.delete(request.dbsession, category)
    return Response(status=204)
