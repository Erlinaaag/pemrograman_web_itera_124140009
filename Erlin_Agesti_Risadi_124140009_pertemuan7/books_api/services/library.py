from sqlalchemy import select
from ..models import Book, Category
class LibraryService:
    @staticmethod
    def list(session, model):
        query = select(model).order_by(model.id)
        if model is Book:
            query = query.where(Book.is_active.is_(True))
        return session.scalars(query).all()
    @staticmethod
    def get(session, model, id):
        item = session.get(model, id)
        return None if model is Book and item and not item.is_active else item
    @staticmethod
    def save(session, model, data, item=None):
        if model is Book and "category_id" in data and not session.get(Category, data["category_id"]):
            raise ValueError("Category not found")
        if item is None:
            item = model(**data)
            session.add(item)
        else:
            for key, value in data.items():
                setattr(item, key, value)
        session.flush()
        return item
    @staticmethod
    def delete(session, item):
        if isinstance(item, Book):
            item.is_active = False
        else:
            if session.scalar(select(Book.id).where(Book.category_id == item.id).limit(1)) is not None:
                raise ValueError("Category is still used by books")
            session.delete(item)
        session.flush()
