from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from ..models import Category, Book, get_database_url

def main():
    with Session(create_engine(get_database_url())) as session, session.begin():
        category = session.scalar(select(Category).where(Category.name == "Teknologi"))
        if category is None:
            category = Category(name="Teknologi")
            session.add(category)
            session.flush()
        if not session.scalar(select(Book).where(Book.isbn == "9781234567890")):
            session.add(Book(title="Dasar Python", author="Tim Perpustakaan", isbn="9781234567890", category_id=category.id))
if __name__ == "__main__":
    main()
