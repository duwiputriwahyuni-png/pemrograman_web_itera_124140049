"""Pengujian endpoint /api/v1/books."""


def _book_payload(category_id, **overrides):
    payload = {
        "title": "Laskar Pelangi",
        "author": "Andrea Hirata",
        "isbn": "9789793062792",
        "price": 95000,
        "stock": 12,
        "category_id": category_id,
    }
    payload.update(overrides)
    return payload


def test_create_and_get_book(testapp, category_id):
    res = testapp.post_json(
        "/api/v1/books", _book_payload(category_id), status=201
    )
    book = res.json
    assert book["title"] == "Laskar Pelangi"
    assert book["category_id"] == category_id
    assert book["category_name"] == "Fiksi"
    assert book["price"] == 95000.0

    res = testapp.get(f"/api/v1/books/{book['id']}", status=200)
    assert res.json["isbn"] == "9789793062792"

    res = testapp.get("/api/v1/books", status=200)
    assert len(res.json) == 1


def test_get_book_not_found(testapp):
    testapp.get("/api/v1/books/9999", status=404)


def test_create_book_unknown_category(testapp):
    res = testapp.post_json(
        "/api/v1/books", _book_payload(9999), status=400
    )
    assert "error" in res.json


def test_create_book_validation_error(testapp, category_id):
    # Harga harus > 0 dan ISBN minimal 10 karakter.
    res = testapp.post_json(
        "/api/v1/books",
        _book_payload(category_id, price=0, isbn="123"),
        status=400,
    )
    assert "price" in res.json["errors"]
    assert "isbn" in res.json["errors"]


def test_update_book_partial_and_isbn_immutable(testapp, category_id):
    res = testapp.post_json(
        "/api/v1/books", _book_payload(category_id), status=201
    )
    book_id = res.json["id"]

    res = testapp.put_json(
        f"/api/v1/books/{book_id}", {"stock": 5}, status=200
    )
    assert res.json["stock"] == 5
    assert res.json["title"] == "Laskar Pelangi"

    # ISBN tidak boleh diubah.
    testapp.put_json(
        f"/api/v1/books/{book_id}",
        {"isbn": "9786020000001"},
        status=400,
    )


def test_delete_book_soft_delete(testapp, category_id):
    res = testapp.post_json(
        "/api/v1/books", _book_payload(category_id), status=201
    )
    book_id = res.json["id"]

    testapp.delete(f"/api/v1/books/{book_id}", status=204)

    # Setelah soft delete, detail 404 dan tidak muncul di daftar.
    testapp.get(f"/api/v1/books/{book_id}", status=404)
    res = testapp.get("/api/v1/books", status=200)
    assert res.json == []
