# Pertemuan 7 — BooksAPI (REST API Pyramid + PostgreSQL)

## Identitas Praktikan

| Keterangan | Informasi |
| --- | --- |
| Nama Lengkap | Duwi Putri Wahyuni |
| NIM | 124140049 |
| Kelas Praktikum | RA |
| Program Studi | Teknik Informatika |
| Perguruan Tinggi | Institut Teknologi Sumatera (ITERA) |
| Mata Kuliah | Pengembangan Aplikasi Web |

## Deskripsi Aplikasi

BooksAPI adalah aplikasi backend REST API bertema perpustakaan, dibangun
dengan **Pyramid**, **SQLAlchemy**, **Alembic**, **PostgreSQL**, dan
**Marshmallow**, mengikuti pola hands-on ProductsAPI tetapi dengan entitas
yang berbeda. Logika bisnis dipisahkan ke *service layer* sehingga views
hanya menangani HTTP (membaca request, memvalidasi input, dan membentuk
respons).

### Relasi Dua Model

Aplikasi memiliki dua model yang berelasi *one-to-many*:

1. **`Category`** (`categories`) — kategori buku.
   Kolom: `id`, `name` (unik), `description` (boleh kosong),
   `is_active`, `created_at`, `updated_at`.
2. **`Book`** (`books`) — buku.
   Kolom: `id`, `title`, `author`, `isbn` (unik), `price` (`Numeric`),
   `stock`, `category_id` (*foreign key* ke `categories.id`),
   `is_active`, `created_at`, `updated_at`.

Satu kategori dapat memiliki banyak buku, dan setiap buku wajib termasuk
ke dalam satu kategori. Relasi dinyatakan dua arah di SQLAlchemy:
`Category.books` ↔ `Book.category` (dengan `back_populates`), sehingga
respons buku dapat menyertakan `category_id` sekaligus `category_name`.

Penghapusan bersifat *soft delete* (`is_active = False`): baris tetap ada
di database, tetapi tidak lagi muncul pada daftar maupun detail.

### Endpoint

| Method | URL | Keterangan | Status sukses |
| --- | --- | --- | --- |
| GET | `/` | Informasi API dan daftar endpoint | 200 |
| GET | `/api/v1/categories` | Daftar kategori aktif | 200 |
| POST | `/api/v1/categories` | Buat kategori baru | 201 |
| GET | `/api/v1/categories/{id}` | Detail kategori | 200 |
| PUT | `/api/v1/categories/{id}` | Perbarui kategori (parsial) | 200 |
| DELETE | `/api/v1/categories/{id}` | Soft delete kategori | 204 |
| GET | `/api/v1/books` | Daftar buku aktif (+ `category_name`) | 200 |
| POST | `/api/v1/books` | Buat buku baru | 201 |
| GET | `/api/v1/books/{id}` | Detail buku | 200 |
| PUT | `/api/v1/books/{id}` | Perbarui buku (parsial, ISBN tidak bisa diubah) | 200 |
| DELETE | `/api/v1/books/{id}` | Soft delete buku | 204 |

Status error: `400` untuk validasi Marshmallow yang gagal, nama kategori
atau ISBN yang duplikat, dan `category_id` yang tidak ditemukan; `404`
untuk data yang tidak ada atau sudah nonaktif (soft-deleted).

Contoh body POST buku:

```json
{
  "title": "Laskar Pelangi",
  "author": "Andrea Hirata",
  "isbn": "9789793062792",
  "price": 95000,
  "stock": 12,
  "category_id": 1
}
```

Aturan validasi Marshmallow antara lain: judul/penulis/nama kategori
minimal 3 karakter, ISBN 10–20 karakter, `price` harus lebih besar dari 0,
dan `stock` tidak boleh negatif.

### Struktur Proyek

```
DuwiPutriWahyuni_124140049_pertemuan7/
├── alembic/                  # Migrasi Alembic
│   ├── env.py
│   └── versions/0001_initial_categories_books.py
├── books_api/
│   ├── __init__.py           # main(): CORS, JSON, baca .env
│   ├── routes.py
│   ├── models/               # Category, Book, meta, session factory
│   ├── schemas/              # Skema Marshmallow (create/update/response)
│   ├── services/             # Service layer (logika bisnis CRUD)
│   ├── views/                # Views HTTP (category, book, cors, default)
│   └── scripts/initialize_db.py
├── tests/                    # Unit test pytest (SQLite sementara)
├── alembic.ini
├── development.ini
├── production.ini
├── testing.ini
├── pytest.ini
├── requirements.txt
├── setup.py
├── .env.example
└── .gitignore
```

## Instalasi

Butuh Python 3.10+ dan PostgreSQL yang berjalan.

```bash
cd DuwiPutriWahyuni_124140049_pertemuan7
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install --upgrade pip setuptools
pip install -e ".[testing]"
```

Perintah di atas memasang dependensi dari `setup.py` (Pyramid,
SQLAlchemy, Alembic, Marshmallow, psycopg2, dan lain-lain) beserta
dependensi pengujian (`pytest`, `webtest`). Daftar yang sama juga
tersedia di `requirements.txt` bila ingin memakai
`pip install -r requirements.txt`.

## Konfigurasi Database & .env

Buat database dan pengguna PostgreSQL:

```sql
CREATE DATABASE books_db;
CREATE USER books_user WITH ENCRYPTED PASSWORD 'books_pass';
GRANT ALL PRIVILEGES ON DATABASE books_db TO books_user;
\c books_db
GRANT ALL ON SCHEMA public TO books_user;
```

Salin berkas contoh konfigurasi menjadi `.env`, lalu sesuaikan
kredensialnya:

```bash
cp .env.example .env
```

Isi `.env`:

```ini
DATABASE_URL=postgresql://books_user:books_pass@localhost:5432/books_db
```

Berkas `.env` asli tidak di-commit ke Git (sudah tercantum di
`.gitignore`, bersama `venv/`, `__pycache__/`, dan `node_modules/`).

## Migrasi Alembic

Terapkan migrasi untuk membuat tabel `categories` dan `books`
(termasuk foreign key `books.category_id` → `categories.id`):

```bash
alembic upgrade head
```

Perintah Alembic lain yang berguna:

```bash
alembic current                                   # revisi yang sedang aktif
alembic history                                   # riwayat migrasi
alembic revision --autogenerate -m "pesan"        # buat migrasi baru dari perubahan model
alembic downgrade -1                              # mundur satu revisi
```

URL database untuk Alembic dibaca dari `DATABASE_URL` di `.env`
(lihat `alembic/env.py`).

Setelah migrasi, isi data contoh (2 kategori dan 3 buku):

```bash
initialize_books_api_db development.ini
```

## Menjalankan Server

```bash
pserve development.ini --reload
```

Server berjalan di <http://localhost:6543>. Coba dengan curl:

```bash
curl http://localhost:6543/
curl http://localhost:6543/api/v1/categories
curl http://localhost:6543/api/v1/books
curl -X POST http://localhost:6543/api/v1/books \
  -H "Content-Type: application/json" \
  -d '{"title":"Bumi Manusia","author":"Pramoedya Ananta Toer","isbn":"9789799731231","price":125000,"stock":7,"category_id":1}'
```

Contoh request lain tersedia di `api_test.http`.

## Menjalankan Pengujian

```bash
pytest
```

Pengujian memakai SQLite sementara (dibuat per test di folder temporer),
sehingga tidak membutuhkan PostgreSQL dan tidak mengganggu database
pengembangan. Test mencakup pembuatan dan pengambilan buku, detail
tidak ditemukan (404), pembuatan kategori beserta validasi gagal (400),
nama kategori/ISBN duplikat, `category_id` tidak ditemukan, pembaruan
parsial dengan ISBN yang tidak dapat diubah, dan soft delete.

Bukti keluaran pengujian dan curl pada saat proyek ini dibuat tersimpan
di `bukti_pengujian.txt`. Pengujian lokal tersebut dijalankan dengan
SQLite karena PostgreSQL tidak tersedia di lingkungan pembuatannya;
konfigurasi PostgreSQL di atas adalah konfigurasi yang dipakai pada
mesin praktikan.
