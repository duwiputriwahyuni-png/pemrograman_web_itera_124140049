"""Skema Marshmallow untuk entitas Category."""

from marshmallow import Schema, fields, validate


class CategoryCreateSchema(Schema):
    """Validasi input pembuatan kategori."""

    name = fields.Str(
        required=True,
        validate=validate.Length(min=3, max=100),
        error_messages={"required": "Nama kategori wajib diisi."},
    )
    description = fields.Str(
        required=False,
        allow_none=True,
        load_default=None,
        validate=validate.Length(max=500),
    )


class CategoryUpdateSchema(Schema):
    """Validasi input pembaruan kategori (semua kolom opsional/parsial)."""

    name = fields.Str(
        required=False,
        validate=validate.Length(min=3, max=100),
    )
    description = fields.Str(
        required=False,
        allow_none=True,
        validate=validate.Length(max=500),
    )


class CategoryResponseSchema(Schema):
    """Bentuk output kategori yang dikirim ke klien."""

    id = fields.Int(dump_only=True)
    name = fields.Str(dump_only=True)
    description = fields.Str(dump_only=True, allow_none=True)
    is_active = fields.Bool(dump_only=True)
    created_at = fields.DateTime(dump_only=True, format="iso")
    updated_at = fields.DateTime(dump_only=True, format="iso")
