from sqlalchemy import Column, String, Text
from sqlalchemy.orm import relationship
from .base import BaseModel
class Category(BaseModel):
    __tablename__ = "categories"
    name = Column(String(100), unique=True, nullable=False)
    description = Column(Text)
    books = relationship("Book", back_populates="category", passive_deletes="all")
