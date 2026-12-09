import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import declarative_base, sessionmaker
Base = declarative_base()
def get_database_url():
    load_dotenv()
    return URL.create("postgresql+psycopg2", username=os.getenv("DB_USER", "postgres"), password=os.getenv("DB_PASSWORD", "postgres"), host=os.getenv("DB_HOST", "localhost"), port=int(os.getenv("DB_PORT", "5432")), database=os.getenv("DB_NAME", "books_api_db"))
from .category import Category
from .book import Book
