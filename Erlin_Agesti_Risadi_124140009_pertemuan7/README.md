# BooksAPI — Praktikum Pertemuan 7
Erlin Agesti Risadi | 124140009 | RB

REST API perpustakaan dengan Pyramid, SQLAlchemy, PostgreSQL, Alembic dan Marshmallow. Category memiliki banyak Book (foreign key category_id dan relationship dua arah). Buku dihapus secara soft delete; kategori yang masih dirujuk tidak dapat dihapus.

## Instalasi Windows PowerShell
Buka folder ini di VS Code.
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install -e .
Copy-Item .env.example .env
```
Edit DB_PASSWORD di .env sesuai password PostgreSQL lokal. Jangan unggah .env.
```powershell
psql -U postgres -h localhost -c "CREATE DATABASE books_api_db;"
python -m alembic -c development.ini upgrade head
python -m books_api.scripts.initialize_db
pserve development.ini
```
Buka http://localhost:6543/api/v1/books dan http://localhost:6543/api/v1/categories.

## Endpoint
GET dan POST /api/v1/books serta /api/v1/categories. GET, PUT, DELETE pada masing-masing path dengan /{id}. Status sukses 200, 201, 204; kesalahan 400, 404, 409. PUT parsial.
Contoh POST kategori: `{"name":"Novel"}`. Contoh POST buku: `{"category_id":1,"title":"Python Dasar","author":"Erlin","isbn":"123456789"}` (sesuaikan ID kategori).

## Pengujian
```powershell
python -m pytest -q
```
Tes menggunakan SQLite in-memory terpisah dari PostgreSQL development. Jalankan juga pengujian manual terhadap PostgreSQL. Frontend bonus tidak disertakan.

## Catatan
Struktur dibuat manual mengikuti lapisan modul, bukan hasil cookiecutter langsung. Transaksi menggunakan tween Pyramid dan session SQLAlchemy, bukan pyramid_tm. Jika SQLAlchemy C extension diblokir Windows, instal ulang versi yang sama dengan DISABLE_SQLALCHEMY_CEXT=1 dan --no-binary=sqlalchemy. Jika driver psycopg2 diblokir, perlu diagnosis terpisah. Jangan menonaktifkan keamanan Windows.

## Swagger UI
Buka http://localhost:6543/docs. OpenAPI tersedia di /openapi.json.
Swagger UI memakai CDN (perlu internet); API lokal tidak memerlukan internet.
Jangan kirim is_active saat POST/PUT buku: field ini read-only dan diatur server.

### Alternatif Menjalankan Server di Windows

Jika pserve.exe diblokir atau server gagal berjalan, gunakan Waitress secara langsung:

```powershell
python -c "from pyramid.paster import get_app; from waitress import serve; app = get_app('development.ini'); serve(app, host='127.0.0.1', port=6543)"
```

Setelah server berjalan, akses:

- Swagger UI: http://127.0.0.1:6543/docs
- OpenAPI: http://127.0.0.1:6543/openapi.json
- Books API: http://127.0.0.1:6543/api/v1/books
- Categories API: http://127.0.0.1:6543/api/v1/categories

Jika psql belum dikenali, sesuaikan PATH dengan lokasi PostgreSQL:
```powershell
$env:Path = "D:\Program Files\PostgreSQL\19\bin;$env:Path"
```
Jika database sudah tersedia, jangan buat ulang. Gunakan .env lokal yang sudah benar, jalankan upgrade head dan seeding (idempoten).

## Urutan praktikum (adaptasi ProductsAPI menjadi BooksAPI)
1. Persiapan: venv, requirements.txt, setup.py (editable install).
2. Konfigurasi: .env, development.ini, models/__init__.py, alembic/env.py.
3. Model: models/base.py, category.py, book.py; relasi 1:N.
4. Migrasi: revisi 0001_library.py sudah disertakan; jalankan upgrade head, lalu scripts/initialize_db.py. Verifikasi dengan psql -c "\\dt" dan SELECT dari kedua tabel.
5. Validasi: schemas/category.py dan book.py; Marshmallow load/dump; PUT parsial.
6. Service: services/library.py; operasi CRUD dan aturan referensi kategori.
7. Endpoint: routes.py, views/library.py, CORS di __init__.py; Swagger tambahan di views/swagger.py.
8. Pengujian: jalankan server, uji CRUD melalui /docs, jalankan python -m pytest -q. Simpan screenshot hasil aktual.

## Hasil Pengujian

Pengujian REST API dilakukan menggunakan Swagger UI dan pytest.

### Pengujian CRUD

| Operasi | Books | Categories |
|---|---|---|
| Create (POST) | Berhasil | Berhasil |
| Read All (GET) | 200 OK | 200 OK |
| Read Detail (GET) | 200 OK | 200 OK |
| Update (PUT) | 200 OK | 200 OK |
| Delete (DELETE) | 204 No Content | 204 No Content |

### Pengujian Validasi

| Status Code | Keterangan | Hasil |
|---|---|---|
| 400 Bad Request | Field tidak sesuai schema | Berhasil |
| 404 Not Found | Data tidak ditemukan | Berhasil |
| 409 Conflict | Kategori masih digunakan oleh buku | Berhasil |

### Unit Testing

Pengujian dilakukan menggunakan perintah:

```powershell
python -m pytest -v
```

Hasil pengujian:

- 4 passed
- 0 failed
- 2 warnings
- Waktu eksekusi: 0.79 detik

Seluruh operasi CRUD pada kedua entitas berhasil dijalankan.
Warning berasal dari penggunaan pkg_resources dan tidak
menyebabkan kegagalan pengujian.

## Pengumpulan
Letakkan folder Erlin_Agesti_Risadi_124140009_pertemuan7 di repositori pemrograman_web_itera_124140009. Jangan unggah venv, .env, __pycache__, node_modules atau cache pengujian. Frontend React tidak disertakan karena opsional.
