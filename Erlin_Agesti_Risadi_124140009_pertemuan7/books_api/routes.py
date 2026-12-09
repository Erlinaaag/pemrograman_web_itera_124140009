from .views.library import collection, detail
from .views.swagger import swagger_ui, openapi

def includeme(config):
    for name in ("books", "categories"):
        config.add_route(name, "/api/v1/" + name)
        config.add_route(name + "_detail", "/api/v1/" + name + r"/{id:\d+}")
        for method in ("GET", "POST"):
            config.add_view(collection, route_name=name, request_method=method, renderer="json")
        for method in ("GET", "PUT", "DELETE"):
            config.add_view(detail, route_name=name + "_detail", request_method=method, renderer="json")
    config.add_route('swagger_ui', '/docs')
    config.add_view(swagger_ui, route_name='swagger_ui', request_method='GET')
    config.add_route('openapi', '/openapi.json')
    config.add_view(openapi, route_name='openapi', request_method='GET', renderer='json')
