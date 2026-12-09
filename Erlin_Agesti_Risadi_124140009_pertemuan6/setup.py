from setuptools import setup, find_packages

requires = [
    'alembic',
    'plaster_pastedeploy',
    'pyramid',
    'pyramid_retry',
    'pyramid_tm',
    'SQLAlchemy>=1.4',
    'transaction',
    'waitress',
    'zope.sqlalchemy>=1.3',
    'psycopg2-binary',
]

tests_require = [
    'WebTest',
    'pytest',
    'pytest-cov',
]

setup(
    name='pyramid_mahasiswa',
    version='0.0',
    description='RESTful API Mahasiswa & Matakuliah (Pyramid + PostgreSQL)',
    author='Erlin Agesti Risadi',
    packages=find_packages(),
    include_package_data=True,
    zip_safe=False,
    extras_require={'testing': tests_require},
    install_requires=requires,
    entry_points={
        'paste.app_factory': [
            'main = pyramid_mahasiswa:main',
        ],
        'console_scripts': [
            'initialize_pyramid_mahasiswa_db = '
            'pyramid_mahasiswa.scripts.initialize_db:main',
        ],
    },
)
