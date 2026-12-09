from setuptools import find_packages, setup

requires = [
    "pyramid>=2.0.2",
    "pyramid-debugtoolbar",
    "pyramid_tm",
    "waitress",
    "sqlalchemy>=2.0.31",
    "zope.sqlalchemy",
    "psycopg2-binary",
    "alembic>=1.13",
    "marshmallow>=3.19,<4",
    "python-dotenv",
]

tests_require = [
    "pytest",
    "webtest",
]

setup(
    name="books_api",
    version="1.0.0",
    description=(
        "BooksAPI - REST API perpustakaan (Category & Book) dengan "
        "Pyramid, SQLAlchemy, Alembic, PostgreSQL, dan Marshmallow."
    ),
    author="Duwi Putri Wahyuni",
    packages=find_packages(exclude=["tests", "alembic"]),
    include_package_data=True,
    zip_safe=False,
    python_requires=">=3.10",
    install_requires=requires,
    extras_require={"testing": tests_require},
    entry_points={
        "paste.app_factory": [
            "main = books_api:main",
        ],
        "console_scripts": [
            "initialize_books_api_db = books_api.scripts.initialize_db:main",
        ],
    },
)
