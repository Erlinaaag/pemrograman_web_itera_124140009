"""Fungsi bantu yang dipakai bersama oleh view Mahasiswa & Matakuliah."""

MAX_INT = 2147483647  # batas kolom Integer PostgreSQL


def json_error(request, status, message):
    """Mengatur status HTTP dan mengembalikan payload error JSON."""
    request.response.status = status
    return {'error': message}


def parse_id(raw_id):
    """Mengubah ID dari URL menjadi int, atau None jika tidak valid."""
    if raw_id.isdigit() and int(raw_id) <= MAX_INT:
        return int(raw_id)
    return None


def get_json(request):
    """Mengambil body JSON berupa objek (dict), atau ValueError."""
    try:
        data = request.json_body
    except ValueError:
        raise ValueError('Body request harus berupa JSON yang valid')
    if not isinstance(data, dict):
        raise ValueError('Body request harus berupa objek JSON')
    return data


def positive_int(value, field):
    """Validasi nilai harus bilangan bulat positif (> 0)."""
    if isinstance(value, bool):
        raise ValueError(f'Field {field} harus berupa bilangan bulat')
    if isinstance(value, float) and not value.is_integer():
        raise ValueError(f'Field {field} harus berupa bilangan bulat')
    try:
        number = int(value)
    except (TypeError, ValueError):
        raise ValueError(f'Field {field} harus berupa bilangan bulat')
    if number <= 0:
        raise ValueError(f'Field {field} harus lebih besar dari 0')
    if number > MAX_INT:
        raise ValueError(f'Field {field} terlalu besar')
    return number


def text_value(value, field):
    """Validasi nilai teks: harus string dan tidak boleh kosong."""
    if not isinstance(value, str):
        raise ValueError(f'Field {field} harus berupa teks')
    value = value.strip()
    if not value:
        raise ValueError(f'Field {field} tidak boleh kosong')
    return value


def optional_text(value, field):
    """Validasi teks opsional: None atau string."""
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError(f'Field {field} harus berupa teks')
    return value
