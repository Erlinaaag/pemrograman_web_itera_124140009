"""
Skrip pengujian otomatis REST API (Mahasiswa & Matakuliah) memakai cURL asli.

Cara pakai (server pserve harus sudah berjalan di terminal lain):
    python test_api.py                    # semua modul, langsung jalan
    python test_api.py --pause            # berhenti tiap langkah (untuk screenshot)
    python test_api.py mahasiswa --pause  # hanya Mahasiswa
    python test_api.py matakuliah --pause # hanya Matakuliah

Tiap langkah menampilkan perintah cURL, status HTTP, dan body JSON.
Dengan --pause layar dibersihkan di setiap langkah sehingga tiap langkah
bisa langsung di-screenshot satu per satu.
"""
import json
import os
import subprocess
import sys

BASE = 'http://localhost:6543'
IS_WIN = os.name == 'nt'
CURL = 'curl.exe' if IS_WIN else 'curl'
PAUSE = '--pause' in sys.argv
_step_no = [0]


def display_command(method, url, body):
    """Menampilkan perintah cURL yang setara (siap salin)."""
    parts = [CURL, '-i', '-X', method, url]
    if body is None:
        return ' '.join(parts)
    raw = json.dumps(body, separators=(',', ':'))
    parts += ['-H', '"Content-Type: application/json"']
    if IS_WIN:
        parts += ['-d', '"' + raw.replace('"', '\\"') + '"']
    else:
        parts += ['-d', "'" + raw + "'"]
    return ' '.join(parts)


def run_curl(method, path, body=None):
    """Menjalankan cURL asli; mengembalikan (status_line, content_type, data)."""
    cmd = [CURL, '-s', '-i', '-X', method, BASE + path]
    if body is not None:
        cmd += ['-H', 'Content-Type: application/json',
                '-d', json.dumps(body)]
    try:
        out = subprocess.run(cmd, capture_output=True).stdout.decode('utf-8')
    except FileNotFoundError:
        sys.exit('cURL tidak ditemukan. Pasang cURL atau gunakan Postman.')
    if not out.strip():
        sys.exit('Tidak ada respons. Pastikan server berjalan: '
                 'pserve development.ini --reload')
    out = out.replace('\r\n', '\n')
    head, _, text = out.partition('\n\n')
    lines = head.splitlines()
    status_line = lines[0]
    ctype = next((l for l in lines if l.lower().startswith('content-type')), '')
    try:
        data = json.loads(text)
    except ValueError:
        data = text
    return status_line, ctype, data


def step(title, method, path, body=None):
    """Satu langkah pengujian: tampilkan perintah + hasil nyata dari server."""
    _step_no[0] += 1
    if PAUSE:
        if _step_no[0] > 1:
            input('\n>> Tekan Enter untuk langkah berikutnya...')
        os.system('cls' if IS_WIN else 'clear')
    print('=' * 70)
    print(f'[{_step_no[0]}] {title}')
    print('=' * 70)
    print('$ ' + display_command(method, BASE + path, body))
    print()
    status_line, ctype, data = run_curl(method, path, body)
    print(status_line)
    if ctype:
        print(ctype)
    print()
    print(json.dumps(data, indent=2, ensure_ascii=False)
          if not isinstance(data, str) else data)
    print()
    return status_line, data


def quiet_cleanup(resource, key, value):
    """Hapus sisa data uji dari eksekusi sebelumnya (agar bisa diulang)."""
    _, _, data = run_curl('GET', f'/api/{resource}')
    if isinstance(data, dict):
        for item in data.get(resource + 's', []):
            if item.get(key) == value:
                run_curl('DELETE', f"/api/{resource}/{item['id']}")


def first_id(resource):
    _, _, data = run_curl('GET', f'/api/{resource}')
    items = data.get(resource + 's', []) if isinstance(data, dict) else []
    if not items:
        sys.exit(f'Data {resource} kosong. Jalankan seeding dulu '
                 '(initialize_db).')
    return items[0]['id']


def test_mahasiswa():
    quiet_cleanup('mahasiswa', 'nim', '67890')
    first = first_id('mahasiswa')
    step('MAHASISWA - READ ALL (GET)', 'GET', '/api/mahasiswa')
    step('MAHASISWA - READ ONE (GET)', 'GET', f'/api/mahasiswa/{first}')
    _, data = step('MAHASISWA - CREATE (POST)', 'POST', '/api/mahasiswa', {
        'nim': '67890', 'nama': 'Ahmad Fadli', 'jurusan': 'Teknik Elektro',
        'tanggal_lahir': '2001-11-05', 'alamat': 'Jl. Mawar No. 10, Surabaya'})
    new_id = data.get('mahasiswa', {}).get('id', 0)
    step('MAHASISWA - VALIDASI 400 (tanpa nim)', 'POST', '/api/mahasiswa',
         {'nama': 'Mahasiswa Tanpa NIM', 'jurusan': 'Informatika'})
    step('MAHASISWA - UPDATE (PUT)', 'PUT', f'/api/mahasiswa/{first}', {
        'jurusan': 'Informatika Medis',
        'alamat': 'Jl. Dipati Ukur No. 88, Bandung'})
    step('MAHASISWA - DELETE (DELETE)', 'DELETE', f'/api/mahasiswa/{new_id}')
    step('MAHASISWA - NOT FOUND 404 (data yang sudah dihapus)', 'GET',
         f'/api/mahasiswa/{new_id}')


def test_matakuliah():
    quiet_cleanup('matakuliah', 'kode_mk', 'IF3110')
    first = first_id('matakuliah')
    step('MATAKULIAH - READ ALL (GET)', 'GET', '/api/matakuliah')
    step('MATAKULIAH - READ ONE (GET)', 'GET', f'/api/matakuliah/{first}')
    _, data = step('MATAKULIAH - CREATE (POST)', 'POST', '/api/matakuliah', {
        'kode_mk': 'IF3110', 'nama_mk': 'Jaringan Komputer',
        'sks': 3, 'semester': 5})
    new_id = data.get('matakuliah', {}).get('id', 0)
    step('MATAKULIAH - VALIDASI 400 (tanpa kode_mk)', 'POST',
         '/api/matakuliah',
         {'nama_mk': 'Tanpa Kode', 'sks': 3, 'semester': 5})
    step('MATAKULIAH - VALIDASI 400 (sks = 0)', 'POST', '/api/matakuliah', {
        'kode_mk': 'IF9999', 'nama_mk': 'Uji SKS Nol',
        'sks': 0, 'semester': 3})
    step('MATAKULIAH - VALIDASI 400 (kode_mk duplikat)', 'POST',
         '/api/matakuliah', {
             'kode_mk': 'IF3110', 'nama_mk': 'Duplikat', 'sks': 2,
             'semester': 4})
    step('MATAKULIAH - UPDATE (PUT)', 'PUT', f'/api/matakuliah/{new_id}',
         {'nama_mk': 'Jaringan Komputer Lanjut', 'sks': 4})
    step('MATAKULIAH - DELETE (DELETE)', 'DELETE',
         f'/api/matakuliah/{new_id}')
    step('MATAKULIAH - NOT FOUND 404 (data yang sudah dihapus)', 'GET',
         f'/api/matakuliah/{new_id}')


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    target = args[0] if args else 'all'
    if target in ('all', 'mahasiswa'):
        test_mahasiswa()
    if target in ('all', 'matakuliah'):
        test_matakuliah()
    print('Selesai.')
