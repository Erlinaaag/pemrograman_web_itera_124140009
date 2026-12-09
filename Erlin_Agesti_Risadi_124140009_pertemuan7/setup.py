from setuptools import setup, find_packages
setup(name="books_api", version="1.0", packages=find_packages(), entry_points={"paste.app_factory": ["main = books_api:main"]})
