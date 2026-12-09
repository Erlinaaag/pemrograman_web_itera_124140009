import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.pool import StaticPool
from webtest import TestApp
from books_api import main
from books_api.models import Base
@pytest.fixture
def app():
    engine = create_engine("sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False})
    @event.listens_for(engine, "connect")
    def foreign_keys(connection, record):
        connection.execute("PRAGMA foreign_keys=ON")
    Base.metadata.create_all(engine)
    yield TestApp(main({}, dbengine=engine))
    engine.dispose()
def test_category_crud(app):
    url = "/api/v1/categories"
    id = app.post_json(url, {"name": "Teknologi"}, status=201).json["id"]
    assert len(app.get(url).json) == 1
    assert app.get(f"{url}/{id}").json["name"] == "Teknologi"
    app.put_json(f"{url}/{id}", {"name": "Sains"}, status=200)
    app.delete(f"{url}/{id}", status=204)
    app.get(f"{url}/{id}", status=404)
def test_book_crud(app):
    id = app.post_json("/api/v1/categories", {"name": "Sains"}).json["id"]
    url = "/api/v1/books"
    data = {"category_id": id, "title": "Python", "author": "Erlin", "isbn": "123456789"}
    book = app.post_json(url, data, status=201).json
    path = f"{url}/{book['id']}"
    assert app.get(path).json["title"] == "Python"
    app.post_json(url, data, status=409)
    app.put_json(path, {"title": "Python Dasar"}, status=200)
    app.delete(f"/api/v1/categories/{id}", status=409)
    app.delete(path, status=204)
    assert app.get(url).json == []
    app.get(path, status=404)
def test_validation(app):
    app.post_json("/api/v1/books", {}, status=400)
    app.post_json("/api/v1/books", {"category_id": 999, "title": "Python", "author": "Erlin", "isbn": "123456"}, status=400)

def test_swagger(app):
    assert 'SwaggerUIBundle' in app.get('/docs').text
    spec = app.get('/openapi.json').json
    assert sum(len(ops) for ops in spec['paths'].values()) == 10
    assert 'is_active' not in spec['components']['schemas']['BookCreate']['properties']
