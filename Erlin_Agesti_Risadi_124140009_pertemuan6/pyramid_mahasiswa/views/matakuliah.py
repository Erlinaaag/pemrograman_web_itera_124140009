from pyramid.view import view_config

from ..models import Matakuliah
from .helpers import (
    json_error, parse_id, get_json, positive_int, text_value)

REQUIRED_FIELDS = ['kode_mk', 'nama_mk', 'sks', 'semester']


def _not_found(request, mk_id):
    return json_error(
        request, 404, f'Matakuliah dengan ID {mk_id} tidak ditemukan')


def _kode_exists(dbsession, kode_mk, exclude_id=None):
    query = dbsession.query(Matakuliah).filter_by(kode_mk=kode_mk)
    if exclude_id is not None:
        query = query.filter(Matakuliah.id != exclude_id)
    return query.first() is not None


def _find(request, raw_id):
    mk_id = parse_id(raw_id)
    if mk_id is None:
        return None
    return request.dbsession.query(Matakuliah).filter_by(id=mk_id).first()


# 1. READ ALL: Menampilkan seluruh daftar mata kuliah
@view_config(route_name='matakuliah_list', renderer='json')
def matakuliah_list(request):
    items = request.dbsession.query(Matakuliah).order_by(
        Matakuliah.id.asc()).all()
    return {'matakuliahs': [m.to_dict() for m in items]}


# 2. READ ONE: Detail mata kuliah berdasarkan ID (404 jika tidak ada)
@view_config(route_name='matakuliah_detail', renderer='json')
def matakuliah_detail(request):
    raw_id = request.matchdict['id']
    mk = _find(request, raw_id)
    if mk is None:
        return _not_found(request, raw_id)
    return {'matakuliah': mk.to_dict()}


# 3. CREATE: Menambahkan mata kuliah baru (400 jika tidak lengkap)
@view_config(route_name='matakuliah_add', renderer='json')
def matakuliah_add(request):
    try:
        data = get_json(request)

        for field in REQUIRED_FIELDS:
            if field not in data or data[field] in (None, ''):
                return json_error(
                    request, 400, f'Field {field} wajib diisi!')

        kode_mk = text_value(data['kode_mk'], 'kode_mk')
        nama_mk = text_value(data['nama_mk'], 'nama_mk')
        sks = positive_int(data['sks'], 'sks')
        semester = positive_int(data['semester'], 'semester')

        dbsession = request.dbsession
        if _kode_exists(dbsession, kode_mk):
            return json_error(
                request, 400, f'Kode MK {kode_mk} sudah terdaftar')

        mk = Matakuliah(
            kode_mk=kode_mk,
            nama_mk=nama_mk,
            sks=sks,
            semester=semester,
        )
        dbsession.add(mk)
        dbsession.flush()  # agar id hasil autoincrement terisi

        return {'success': True, 'matakuliah': mk.to_dict()}
    except ValueError as e:
        return json_error(request, 400, str(e))


# 4. UPDATE: Memperbarui mata kuliah yang ada
@view_config(route_name='matakuliah_update', renderer='json')
def matakuliah_update(request):
    raw_id = request.matchdict['id']
    mk = _find(request, raw_id)
    if mk is None:
        return _not_found(request, raw_id)

    try:
        data = get_json(request)

        # Validasi seluruh input dulu, baru terapkan perubahan
        new_kode = (text_value(data['kode_mk'], 'kode_mk')
                    if 'kode_mk' in data else None)
        new_nama = (text_value(data['nama_mk'], 'nama_mk')
                    if 'nama_mk' in data else None)
        new_sks = positive_int(data['sks'], 'sks') if 'sks' in data else None
        new_semester = (positive_int(data['semester'], 'semester')
                        if 'semester' in data else None)

        if new_kode is not None and _kode_exists(
                request.dbsession, new_kode, exclude_id=mk.id):
            return json_error(
                request, 400, f'Kode MK {new_kode} sudah terdaftar')

        if new_kode is not None:
            mk.kode_mk = new_kode
        if new_nama is not None:
            mk.nama_mk = new_nama
        if new_sks is not None:
            mk.sks = new_sks
        if new_semester is not None:
            mk.semester = new_semester

        return {'success': True, 'matakuliah': mk.to_dict()}
    except ValueError as e:
        return json_error(request, 400, str(e))


# 5. DELETE: Menghapus mata kuliah berdasarkan ID
@view_config(route_name='matakuliah_delete', renderer='json')
def matakuliah_delete(request):
    raw_id = request.matchdict['id']
    mk = _find(request, raw_id)
    if mk is None:
        return _not_found(request, raw_id)

    request.dbsession.delete(mk)
    return {'success': True,
            'message': f'Matakuliah dengan ID {raw_id} berhasil dihapus'}
