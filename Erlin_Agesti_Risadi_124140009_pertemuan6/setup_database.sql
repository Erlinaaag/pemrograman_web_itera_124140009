-- Jalankan dengan:  psql -U postgres -f setup_database.sql
CREATE USER pyramid_user WITH ENCRYPTED PASSWORD 'pyramid_pass';
CREATE DATABASE pyramid_mahasiswa OWNER pyramid_user;
GRANT ALL PRIVILEGES ON DATABASE pyramid_mahasiswa TO pyramid_user;

-- PostgreSQL 15 ke atas: izin pada schema public
\c pyramid_mahasiswa
GRANT ALL ON SCHEMA public TO pyramid_user;
