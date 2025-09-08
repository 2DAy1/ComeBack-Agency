from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

# Прості моделі без складних валідацій
class AuthorCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)

class Author(BaseModel):
    id: int
    name: str
    created_at: datetime

class BookCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    author_id: int
    genre: str
    published_year: int = Field(..., ge=1800, le=2024)

class BookUpdate(BaseModel):
    title: Optional[str] = None
    genre: Optional[str] = None
    published_year: Optional[int] = None

class Book(BaseModel):
    id: int
    title: str
    author_id: int
    genre: str
    published_year: int
    created_at: datetime

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str
    password: str = Field(..., min_length=6)

class User(BaseModel):
    id: int
    username: str
    email: str
    created_at: datetime

class Token(BaseModel):
    access_token: str
    token_type: str
