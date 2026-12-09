# Praktikum Pertemuan 6 - RESTful API Mahasiswa & Matakuliah (Pyramid + PostgreSQL)

## Identitas Praktikan
- **Nama Lengkap** : Erlin Agesti Risadi
- **NIM**          : 124140009
- **Kelas Praktikum** : (RB)

## Deskripsi Aplikasi
Aplikasi RESTful API berbasis Pyramid Framework, SQLAlchemy ORM, Alembic,
dan PostgreSQL. Terdiri dari dua modul CRUD:
- **Mahasiswa** (`/api/mahasiswa`)
- **Matakuliah** (`/api/matakuliah`)

## Instalasi & Menjalankan
```bash
# 1. Virtual environment
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate.bat

# 2. Install dependensi
pip install --upgrade pip setuptools
pip install -e ".[testing]"
pip install psycopg2-binary

# 3. Siapkan database PostgreSQL (lewat psql -U postgres)
#    CREATE DATABASE pyramid_mahasiswa;
#    CREATE USER pyramid_user WITH ENCRYPTED PASSWORD 'pyramid_pass';
#    GRANT ALL PRIVILEGES ON DATABASE pyramid_mahasiswa TO pyramid_user;
#    \c pyramid_mahasiswa
#    GRANT ALL ON SCHEMA public TO pyramid_user;

# 4. Migrasi database
alembic -c development.ini upgrade head

# 5. Seeding data awal
python -m pyramid_mahasiswa.scripts.initialize_db development.ini

# 6. Jalankan server
pserve development.ini --reload
```
Server berjalan di http://localhost:6543

## Daftar Endpoint
| Method | URL | Keterangan |
|---|---|---|
| GET | /api/mahasiswa | Daftar mahasiswa |
| GET | /api/mahasiswa/{id} | Detail mahasiswa |
| POST | /api/mahasiswa | Tambah mahasiswa |
| PUT | /api/mahasiswa/{id} | Ubah mahasiswa |
| DELETE | /api/mahasiswa/{id} | Hapus mahasiswa |
| GET | /api/matakuliah | Daftar matakuliah |
| GET | /api/matakuliah/{id} | Detail matakuliah (404 jika tidak ada) |
| POST | /api/matakuliah | Tambah matakuliah (400 jika tidak lengkap/tidak valid) |
| PUT | /api/matakuliah/{id} | Ubah matakuliah |
| DELETE | /api/matakuliah/{id} | Hapus matakuliah |

## Contoh Pengujian cURL (Matakuliah)
```bash
curl http://localhost:6543/api/matakuliah
curl http://localhost:6543/api/matakuliah/1
curl -X POST http://localhost:6543/api/matakuliah \
  -H "Content-Type: application/json" \
  -d '{"kode_mk":"IF3110","nama_mk":"Jaringan Komputer","sks":3,"semester":5}'
curl -X PUT http://localhost:6543/api/matakuliah/1 \
  -H "Content-Type: application/json" -d '{"sks":4}'
curl -X DELETE http://localhost:6543/api/matakuliah/4
# Uji validasi (400): sks = 0
curl -X POST http://localhost:6543/api/matakuliah \
  -H "Content-Type: application/json" \
  -d '{"kode_mk":"IF9999","nama_mk":"Tes","sks":0,"semester":3}'
```

## Bukti Pengujian (Screenshot)

### Mahasiswa
- GET all: ![](screenshots/mahasiswa_get_all.png)
- GET one: ![](screenshots/mahasiswa_get_one.png)
- POST: ![](screenshots/mahasiswa_post.png)
- PUT: ![](screenshots/mahasiswa_put.png)
- DELETE: ![](screenshots/mahasiswa_delete.png)

### Matakuliah
- GET all: ![](screenshots/matakuliah_get_all.png)
- GET one : ![](screenshots/matakuliah_get_one.png)
- POST : ![](screenshots/matakuliah_post.png)
- PUT: ![](screenshots/matakuliah_put.png)
- DELETE: ![](screenshots/matakuliah_delete.png)
