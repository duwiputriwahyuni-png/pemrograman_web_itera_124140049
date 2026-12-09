"""Skema Marshmallow untuk entitas Book."""

from marshmallow import Schema, fields, validate


class BookCreateSchema(Schema):
    """Validasi input pembuatan buku."""

    title = fields.Str(
        required=True,
        validate=validate.Length(min=3, max=200),
        error_messages={"required": "Judul buku wajib diisi."},
    )
    author = fields.Str(
        required=True,
        validate=validate.Length(min=3, max=100),
        error_messages={"required": "Penulis wajib diisi."},
    )
    isbn = fields.Str(
        required=True,
        validate=validate.Length(min=10, max=20),
        error_messages={"required": "ISBN wajib diisi."},
    )
    price = fields.Decimal(
        required=True,
        places=2,
        validate=validate.Range(min=0, min_inclusive=False),
        error_messages={"required": "Harga wajib diisi."},
    )
    stock = fields.Int(
        required=False,
        load_default=0,
        validate=validate.Range(min=0),
    )
    category_id = fields.Int(
        required=True,
        validate=validate.Range(min=1),
        error_messages={"required": "category_id wajib diisi."},
    )


class BookUpdateSchema(Schema):
    """Validasi pembaruan buku (parsial).

    ISBN sengaja tidak ada di skema ini: ISBN adalah identitas buku
    dan tidak boleh diubah setelah buku dibuat. Mengirim ``isbn``
    pada PUT akan ditolak sebagai kolom tidak dikenal (400).
    """

    title = fields.Str(required=False, validate=validate.Length(min=3, max=200))
    author = fields.Str(required=False, validate=validate.Length(min=3, max=100))
    price = fields.Decimal(
        required=False,
        places=2,
        validate=validate.Range(min=0, min_inclusive=False),
    )
    stock = fields.Int(required=False, validate=validate.Range(min=0))
    category_id = fields.Int(required=False, validate=validate.Range(min=1))


class BookResponseSchema(Schema):
    """Bentuk output buku, termasuk nama kategorinya."""

    id = fields.Int(dump_only=True)
    title = fields.Str(dump_only=True)
    author = fields.Str(dump_only=True)
    isbn = fields.Str(dump_only=True)
    price = fields.Float(dump_only=True)
    stock = fields.Int(dump_only=True)
    category_id = fields.Int(dump_only=True)
    category_name = fields.Method("get_category_name", dump_only=True)
    is_active = fields.Bool(dump_only=True)
    created_at = fields.DateTime(dump_only=True, format="iso")
    updated_at = fields.DateTime(dump_only=True, format="iso")

    def get_category_name(self, obj):
        category = getattr(obj, "category", None)
        return category.name if category is not None else None
