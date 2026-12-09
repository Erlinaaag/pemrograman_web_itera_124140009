from pyramid.view import view_config


@view_config(route_name='home', renderer='json')
def home(request):
    """Halaman utama: ringkasan endpoint API."""
    return {
        'aplikasi': 'RESTful API Mahasiswa & Matakuliah (Pyramid)',
        'endpoints': {
            'mahasiswa': '/api/mahasiswa',
            'matakuliah': '/api/matakuliah',
        },
    }
