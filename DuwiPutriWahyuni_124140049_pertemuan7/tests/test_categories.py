"""Pengujian endpoint /api/v1/categories."""


def test_create_and_list_category(testapp):
    res = testapp.post_json(
        "/api/v1/categories",
        {"name": "Sejarah", "description": "Buku sejarah."},
        status=201,
    )
    assert res.json["name"] == "Sejarah"
    assert res.json["is_active"] is True

    res = testapp.get("/api/v1/categories", status=200)
    names = [item["name"] for item in res.json]
    assert "Fiksi" in names
    assert "Sejarah" in names


def test_create_category_validation_error(testapp):
    # Nama terlalu pendek (< 3 karakter) harus ditolak Marshmallow.
    res = testapp.post_json(
        "/api/v1/categories", {"name": "ab"}, status=400
    )
    assert "name" in res.json["errors"]


def test_create_category_duplicate_name(testapp):
    # "Fiksi" sudah ada dari seed.
    res = testapp.post_json(
        "/api/v1/categories", {"name": "Fiksi"}, status=400
    )
    assert "error" in res.json


def test_get_category_not_found(testapp):
    testapp.get("/api/v1/categories/9999", status=404)
