from marshmallow import ValidationError
from pyramid.httpexceptions import HTTPBadRequest, HTTPNotFound, HTTPConflict, HTTPNoContent
from sqlalchemy.exc import IntegrityError
from ..models import Book, Category
from ..schemas.book import BookSchema
from ..schemas.category import CategorySchema
from ..services.library import LibraryService as Service

def collection(request):
    model, schema = resources(request)
    if request.method == "GET":
        return schema.dump(Service.list(request.dbsession, model), many=True)
    item = save(request, model, schema)
    request.response.status = 201
    return schema.dump(item)

def detail(request):
    model, schema = resources(request)
    item = Service.get(request.dbsession, model, int(request.matchdict["id"]))
    if item is None:
        raise HTTPNotFound(json={"error": "Not found"})
    if request.method == "GET":
        return schema.dump(item)
    if request.method == "DELETE":
        try:
            Service.delete(request.dbsession, item)
        except (ValueError, IntegrityError):
            raise HTTPConflict(json={"error": "Category is still used by books"})
        return HTTPNoContent()
    return schema.dump(save(request, model, schema, item))

def resources(request):
    return (Book, BookSchema()) if request.matched_route.name.startswith("books") else (Category, CategorySchema())

def save(request, model, schema, item=None):
    try:
        data = schema.load(request.json_body, partial=item is not None)
        return Service.save(request.dbsession, model, data, item)
    except ValidationError as exc:
        raise HTTPBadRequest(json={"errors": exc.messages})
    except ValueError as exc:
        raise HTTPBadRequest(json={"error": str(exc)})
    except IntegrityError:
        raise HTTPConflict(json={"error": "Duplicate name or ISBN, or invalid reference"})
