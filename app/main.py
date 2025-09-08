from fastapi import FastAPI, HTTPException, Depends, status, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import List, Optional
from datetime import timedelta

from app.config import settings
from app.models import Book, BookCreate, BookUpdate, Author, AuthorCreate, User, UserCreate, Token
from app.crud import BookCRUD, AuthorCRUD, UserCRUD
from app.auth import authenticate_user, create_access_token, get_current_active_user, get_password_hash
from app.database import db

# Initialize FastAPI app
app = FastAPI(
    title="Book Management System",
    description="Simple book management system with CRUD operations",
    version="1.0.0"
)

# Authentication endpoints
@app.post("/auth/register", response_model=User)
async def register_user(user: UserCreate):
    """Register a new user"""
    # Check if user already exists
    existing_user = UserCRUD.get_user_by_username(user.username)
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    
    # Create user
    hashed_password = get_password_hash(user.password)
    new_user = UserCRUD.create_user(user, hashed_password)
    
    if not new_user:
        raise HTTPException(status_code=500, detail="Failed to create user")
    
    return new_user

@app.post("/auth/login", response_model=Token)
async def login_user(username: str, password: str):
    """Login user and return access token"""
    user = authenticate_user(username, password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )
    
    access_token = create_access_token(data={"sub": user["username"]})
    return {"access_token": access_token, "token_type": "bearer"}

# Book endpoints
@app.post("/books", response_model=Book)
async def create_book(
    book: BookCreate,
    current_user: dict = Depends(get_current_active_user)
):
    """Create a new book"""
    # Verify author exists
    author = AuthorCRUD.get_author_by_id(book.author_id)
    if not author:
        raise HTTPException(status_code=404, detail="Author not found")
    
    new_book = BookCRUD.create_book(book)
    if not new_book:
        raise HTTPException(status_code=500, detail="Failed to create book")
    
    return new_book

@app.get("/books")
async def get_books(
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100),
    title: Optional[str] = None,
    genre: Optional[str] = None
):
    """Get books with simple filtering and pagination"""
    skip = (page - 1) * per_page
    books, total = BookCRUD.get_books(
        skip=skip,
        limit=per_page,
        title=title,
        genre=genre
    )
    
    return {
        "books": books,
        "total": total,
        "page": page,
        "per_page": per_page
    }

@app.get("/books/{book_id}", response_model=Book)
async def get_book(book_id: int):
    """Get a specific book by ID"""
    book = BookCRUD.get_book_by_id(book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book

@app.put("/books/{book_id}", response_model=Book)
async def update_book(
    book_id: int,
    book_update: BookUpdate,
    current_user: dict = Depends(get_current_active_user)
):
    """Update a book"""
    updated_book = BookCRUD.update_book(book_id, book_update)
    if not updated_book:
        raise HTTPException(status_code=404, detail="Book not found")
    return updated_book

@app.delete("/books/{book_id}")
async def delete_book(
    book_id: int,
    current_user: dict = Depends(get_current_active_user)
):
    """Delete a book"""
    success = BookCRUD.delete_book(book_id)
    if not success:
        raise HTTPException(status_code=404, detail="Book not found")
    return {"message": "Book deleted successfully"}

# Author endpoints
@app.post("/authors", response_model=Author)
async def create_author(
    author: AuthorCreate,
    current_user: dict = Depends(get_current_active_user)
):
    """Create a new author"""
    new_author = AuthorCRUD.create_author(author)
    if not new_author:
        raise HTTPException(status_code=500, detail="Failed to create author")
    return new_author

@app.get("/authors", response_model=List[Author])
async def get_authors():
    """Get all authors"""
    authors = AuthorCRUD.get_authors()
    return authors

@app.get("/authors/{author_id}", response_model=Author)
async def get_author(author_id: int):
    """Get a specific author by ID"""
    author = AuthorCRUD.get_author_by_id(author_id)
    if not author:
        raise HTTPException(status_code=404, detail="Author not found")
    return author

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
