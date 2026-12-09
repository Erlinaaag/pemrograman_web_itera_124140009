from pyramid.config import Configurator
from pyramid.events import NewResponse
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from .models import get_database_url

def main(global_config, **settings):
    engine = settings.get("dbengine") or create_engine(get_database_url())
    factory = sessionmaker(bind=engine)
    with Configurator(settings=settings) as config:
        config.registry.session_factory = factory
        config.add_tween("books_api.transaction_tween", over="pyramid.tweens.excview_tween_factory")
        config.add_subscriber(cors, NewResponse)
        config.add_route("cors", "/{path:.*}", request_method="OPTIONS")
        config.add_view(lambda request: {}, route_name="cors", renderer="json")
        config.add_route("home", "/")
        config.add_view(lambda request: {"status": "ok", "service": "BooksAPI"}, route_name="home", renderer="json")
        config.include(".routes")
        return config.make_wsgi_app()

def transaction_tween(handler, registry):
    def wrapped(request):
        with registry.session_factory() as session:
            request.dbsession = session
            try:
                response = handler(request)
                if response.status_int < 400:
                    session.commit()
                else:
                    session.rollback()
                return response
            except Exception:
                session.rollback()
                raise
    return wrapped

def cors(event):
    event.response.headers.update({"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS", "Access-Control-Allow-Headers": "Content-Type, Authorization"})
