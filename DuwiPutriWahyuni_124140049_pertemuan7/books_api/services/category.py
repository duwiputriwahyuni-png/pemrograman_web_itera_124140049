"""Logika bisnis untuk entitas Category."""

from sqlalchemy import select

from ..models.category import Category


class CategoryService:
    """Operasi CRUD kategori dengan soft delete."""

    @staticmethod
    def get_all(dbsession):
        """Ambil semua kategori yang masih aktif."""
        stmt = (
            select(Category)
            .where(Category.is_active.is_(True))
            .order_by(Category.id)
        )
        return list(dbsession.scalars(stmt).all())

    @staticmethod
    def get_by_id(dbsession, category_id):
        """Ambil kategori aktif berdasarkan id, atau None."""
        stmt = select(Category).where(
            Category.id == category_id,
            Category.is_active.is_(True),
        )
        return dbsession.scalars(stmt).first()

    @staticmethod
    def get_by_name(dbsession, name):
        """Ambil kategori berdasarkan nama (termasuk yang nonaktif).

        Dipakai untuk memeriksa keunikan nama, karena constraint
        UNIQUE di database berlaku juga untuk baris soft-deleted.
        """
        stmt = select(Category).where(Category.name == name)
        return dbsession.scalars(stmt).first()

    @classmethod
    def create(cls, dbsession, data):
        """Buat kategori baru; tolak nama yang sudah dipakai."""
        if cls.get_by_name(dbsession, data["name"]) is not None:
            raise ValueError(
                f"Kategori dengan nama '{data['name']}' sudah ada."
            )
        category = Category(
            name=data["name"],
            description=data.get("description"),
        )
        dbsession.add(category)
        dbsession.flush()
        return category

    @classmethod
    def update(cls, dbsession, category, data):
        """Perbarui kategori; tolak nama baru yang sudah dipakai lain."""
        new_name = data.get("name")
        if new_name is not None and new_name != category.name:
            existing = cls.get_by_name(dbsession, new_name)
            if existing is not None and existing.id != category.id:
                raise ValueError(
                    f"Kategori dengan nama '{new_name}' sudah ada."
                )
        for field in ("name", "description"):
            if field in data:
                setattr(category, field, data[field])
        dbsession.flush()
        return category

    @staticmethod
    def delete(dbsession, category):
        """Soft delete: tandai nonaktif, baris tetap ada di database."""
        category.is_active = False
        dbsession.flush()
        return category
