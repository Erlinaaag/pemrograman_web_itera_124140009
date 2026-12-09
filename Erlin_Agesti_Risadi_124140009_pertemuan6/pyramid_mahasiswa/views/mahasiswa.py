import datetime

from pyramid.view import view_config

from ..models import Mahasiswa
from .helpers import (
    json_error, parse_id, get_json, text_value, optional_text)


def _not_found(request, mhs_id):
    return json_error(
        request, 404, f'Mahasiswa dengan ID {mhs_id} tidak ditemukan')


def _parse_tanggal(value):
    """Mengubah string YYYY-MM-DD menjadi date, atau ValueError."""
    try:
        return datetime.date.fromisoformat(value)
    except (TypeError, ValueError):
        raise ValueError(
            'Format tanggal lahir tidak valid. Gunakan format YYYY-MM-DD')


def _nim_exists(dbsession, nim, exclude_id=None):
    query = dbsession.query(Mahasiswa).filter_by(nim=nim)
    if exclude_id is not None:
        query = query.filter(Mahasiswa.id != exclude_id)
    return query.first() is not None


# 1. READ ALL: Menampilkan daftar seluruh mahasiswa
@view_config(route_name='mahasiswa_list', renderer='json')
def mahasiswa_list(request):
    mahasiswas = request.dbsession.query(Mahasiswa).order_by(
        Mahasiswa.id.asc()).all()
    return {'mahasiswas': [m.to_dict() for m in mahasiswas]}


# 2. READ ONE: Detail satu mahasiswa berdasarkan ID
@view_config(route_name='mahasiswa_detail', renderer='json')
def mahasiswa_detail(request):
    raw_id = request.matchdict['id']
    mhs_id = parse_id(raw_id)
    mahasiswa = None
    if mhs_id is not None:
        mahasiswa = request.dbsession.query(Mahasiswa).filter_by(
            id=mhs_id).first()
    if mahasiswa is None:
        return _not_found(request, raw_id)
    return {'mahasiswa': mahasiswa.to_dict()}


# 3. CREATE: Menambahkan mahasiswa baru dari payload JSON
@view_config(route_name='mahasiswa_add', renderer='json')
def mahasiswa_add(request):
    try:
        data = get_json(request)

        for field in ['nim', 'nama', 'jurusan']:
            if field not in data or not data[field]:
                return json_error(
                    request, 400, f'Field {field} wajib diisi!')

        nim = text_value(data['nim'], 'nim')
        nama = text_value(data['nama'], 'nama')
        jurusan = text_value(data['jurusan'], 'jurusan')
        alamat = optional_text(data.get('alamat'), 'alamat')

        tanggal_lahir = None
        if data.get('tanggal_lahir'):
            tanggal_lahir = _parse_tanggal(data['tanggal_lahir'])

        dbsession = request.dbsession
        if _nim_exists(dbsession, nim):
            return json_error(request, 400, f'NIM {nim} sudah terdaftar')

        mahasiswa = Mahasiswa(
            nim=nim,
            nama=nama,
            jurusan=jurusan,
            tanggal_lahir=tanggal_lahir,
            alamat=alamat,
        )
        dbsession.add(mahasiswa)
        # flush agar INSERT dieksekusi dan id dari PostgreSQL terisi
        dbsession.flush()

        return {'success': True, 'mahasiswa': mahasiswa.to_dict()}
    except ValueError as e:
        return json_error(request, 400, str(e))


# 4. UPDATE: Mengubah data mahasiswa yang sudah ada
@view_config(route_name='mahasiswa_update', renderer='json')
def mahasiswa_update(request):
    dbsession = request.dbsession
    raw_id = request.matchdict['id']
    mhs_id = parse_id(raw_id)
    mahasiswa = None
    if mhs_id is not None:
        mahasiswa = dbsession.query(Mahasiswa).filter_by(id=mhs_id).first()
    if mahasiswa is None:
        return _not_found(request, raw_id)

    try:
        data = get_json(request)

        # Validasi seluruh input dulu, baru terapkan perubahan
        changes = {}
        for field in ('nim', 'nama', 'jurusan'):
            if field in data:
                changes[field] = text_value(data[field], field)
        if 'alamat' in data:
            changes['alamat'] = optional_text(data['alamat'], 'alamat')

        if 'nim' in changes and _nim_exists(
                dbsession, changes['nim'], exclude_id=mahasiswa.id):
            return json_error(
                request, 400, f"NIM {changes['nim']} sudah terdaftar")

        if 'tanggal_lahir' in data:
            changes['tanggal_lahir'] = (
                _parse_tanggal(data['tanggal_lahir'])
                if data['tanggal_lahir'] else None)

        for field, value in changes.items():
            setattr(mahasiswa, field, value)

        return {'success': True, 'mahasiswa': mahasiswa.to_dict()}
    except ValueError as e:
        return json_error(request, 400, str(e))


# 5. DELETE: Menghapus data mahasiswa
@view_config(route_name='mahasiswa_delete', renderer='json')
def mahasiswa_delete(request):
    dbsession = request.dbsession
    raw_id = request.matchdict['id']
    mhs_id = parse_id(raw_id)
    mahasiswa = None
    if mhs_id is not None:
        mahasiswa = dbsession.query(Mahasiswa).filter_by(id=mhs_id).first()
    if mahasiswa is None:
        return _not_found(request, raw_id)

    dbsession.delete(mahasiswa)
    return {'success': True,
            'message': f'Mahasiswa dengan ID {raw_id} berhasil dihapus'}
