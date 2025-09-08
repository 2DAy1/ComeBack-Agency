from typing import List, Optional, Dict, Any
from app.database import db
from app.models import BookCreate, BookUpdate, AuthorCreate, UserCreate

class BookCRUD:
    @staticmethod
    def create_book(book: BookCreate) -> Dict[str, Any]:
        """Create a new book"""
        query = """
            INSERT INTO books (title, author_id, genre, published_year)
            VALUES (%s, %s, %s, %s)
            RETURNING *
        """
        result = db.execute_query_one(query, (
            book.title, book.author_id, book.genre, book.published_year
        ))
        return dict(result) if result else None

    @staticmethod
    def get_book_by_id(book_id: int) -> Optional[Dict[str, Any]]:
        """Get a book by ID"""
        query = "SELECT * FROM books WHERE id = %s"
        result = db.execute_query_one(query, (book_id,))
        return dict(result) if result else None

    @staticmethod
    def get_books(skip: int = 0, limit: int = 100, title: Optional[str] = None, genre: Optional[str] = None) -> tuple[List[Dict[str, Any]], int]:
        """Get books with simple filtering and pagination"""
        where_conditions = []
        params = []
        
        if title:
            where_conditions.append("title ILIKE %s")
            params.append(f"%{title}%")
        
        if genre:
            where_conditions.append("genre = %s")
            params.append(genre)
        
        where_clause = "WHERE " + " AND ".join(where_conditions) if where_conditions else ""
        
        # Count total
        count_query = f"SELECT COUNT(*) FROM books {where_clause}"
        total = db.execute_query_one(count_query, tuple(params))['count']
        
        # Get results
        query = f"SELECT * FROM books {where_clause} ORDER BY title LIMIT %s OFFSET %s"
        params.extend([limit, skip])
        results = db.execute_query(query, tuple(params), fetch=True)
        
        return [dict(row) for row in results], total

    @staticmethod
    def update_book(book_id: int, book_update: BookUpdate) -> Optional[Dict[str, Any]]:
        """Update a book"""
        update_fields = []
        params = []
        
        if book_update.title is not None:
            update_fields.append("title = %s")
            params.append(book_update.title)
        
        if book_update.genre is not None:
            update_fields.append("genre = %s")
            params.append(book_update.genre)
        
        if book_update.published_year is not None:
            update_fields.append("published_year = %s")
            params.append(book_update.published_year)
        
        if not update_fields:
            return BookCRUD.get_book_by_id(book_id)
        
        params.append(book_id)
        
        query = f"""
            UPDATE books 
            SET {', '.join(update_fields)}
            WHERE id = %s
            RETURNING *
        """
        
        result = db.execute_query_one(query, tuple(params))
        return dict(result) if result else None

    @staticmethod
    def delete_book(book_id: int) -> bool:
        """Delete a book"""
        query = "DELETE FROM books WHERE id = %s"
        rows_affected = db.execute_query(query, (book_id,))
        return rows_affected > 0

class AuthorCRUD:
    @staticmethod
    def create_author(author: AuthorCreate) -> Dict[str, Any]:
        """Create a new author"""
        query = "INSERT INTO authors (name) VALUES (%s) RETURNING *"
        result = db.execute_query_one(query, (author.name,))
        return dict(result) if result else None

    @staticmethod
    def get_author_by_id(author_id: int) -> Optional[Dict[str, Any]]:
        """Get an author by ID"""
        query = "SELECT * FROM authors WHERE id = %s"
        result = db.execute_query_one(query, (author_id,))
        return dict(result) if result else None

    @staticmethod
    def get_authors() -> List[Dict[str, Any]]:
        """Get all authors"""
        query = "SELECT * FROM authors ORDER BY name"
        results = db.execute_query(query, (), fetch=True)
        return [dict(row) for row in results]

class UserCRUD:
    @staticmethod
    def create_user(user: UserCreate, hashed_password: str) -> Dict[str, Any]:
        """Create a new user"""
        query = """
            INSERT INTO users (username, email, hashed_password)
            VALUES (%s, %s, %s)
            RETURNING id, username, email, created_at
        """
        result = db.execute_query_one(query, (user.username, user.email, hashed_password))
        return dict(result) if result else None

    @staticmethod
    def get_user_by_username(username: str) -> Optional[Dict[str, Any]]:
        """Get a user by username"""
        query = "SELECT * FROM users WHERE username = %s"
        result = db.execute_query_one(query, (username,))
        return dict(result) if result else None
