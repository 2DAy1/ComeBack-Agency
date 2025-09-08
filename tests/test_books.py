import pytest
from fastapi.testclient import TestClient

class TestBooks:
    """Test book-related endpoints."""
    
    def test_create_book_success(self, test_client, auth_headers, sample_author):
        """Test successful book creation."""
        book_data = {
            "title": "New Test Book",
            "author_id": sample_author["id"],
            "genre": "Science Fiction",
            "published_year": 2021,
            "isbn": "978-0987654321",
            "description": "A new test book",
            "page_count": 400,
            "language": "English",
            "price": 24.99
        }
        
        response = test_client.post("/books", json=book_data, headers=auth_headers)
        assert response.status_code == 200
        
        data = response.json()
        assert data["title"] == "New Test Book"
        assert data["author_id"] == sample_author["id"]
        assert data["genre"] == "Science Fiction"
        assert data["published_year"] == 2021
        assert data["isbn"] == "978-0987654321"
        assert "id" in data
        assert "created_at" in data
    
    def test_create_book_invalid_author(self, test_client, auth_headers):
        """Test book creation with invalid author ID."""
        book_data = {
            "title": "Test Book",
            "author_id": 99999,  # Non-existent author
            "genre": "Fiction",
            "published_year": 2020
        }
        
        response = test_client.post("/books", json=book_data, headers=auth_headers)
        assert response.status_code == 404
        assert "Author not found" in response.json()["detail"]
    
    def test_create_book_invalid_data(self, test_client, auth_headers, sample_author):
        """Test book creation with invalid data."""
        # Test with invalid year
        book_data = {
            "title": "Test Book",
            "author_id": sample_author["id"],
            "genre": "Fiction",
            "published_year": 1500  # Too old
        }
        response = test_client.post("/books", json=book_data, headers=auth_headers)
        assert response.status_code == 422
        
        # Test with invalid ISBN
        book_data = {
            "title": "Test Book",
            "author_id": sample_author["id"],
            "genre": "Fiction",
            "published_year": 2020,
            "isbn": "invalid-isbn"
        }
        response = test_client.post("/books", json=book_data, headers=auth_headers)
        assert response.status_code == 422
    
    def test_get_books_pagination(self, test_client, sample_book):
        """Test getting books with pagination."""
        response = test_client.get("/books?page=1&per_page=5")
        assert response.status_code == 200
        
        data = response.json()
        assert "books" in data
        assert "total" in data
        assert "page" in data
        assert "per_page" in data
        assert "total_pages" in data
        assert data["page"] == 1
        assert data["per_page"] == 5
    
    def test_get_books_filtering(self, test_client, sample_book):
        """Test getting books with filters."""
        # Filter by title
        response = test_client.get(f"/books?title=Test")
        assert response.status_code == 200
        data = response.json()
        assert len(data["books"]) >= 1
        
        # Filter by genre
        response = test_client.get("/books?genre=Fiction")
        assert response.status_code == 200
        data = response.json()
        for book in data["books"]:
            assert book["genre"] == "Fiction"
        
        # Filter by year range
        response = test_client.get("/books?year_from=2019&year_to=2021")
        assert response.status_code == 200
        data = response.json()
        for book in data["books"]:
            assert 2019 <= book["published_year"] <= 2021
    
    def test_get_books_sorting(self, test_client, sample_book):
        """Test getting books with sorting."""
        # Sort by title ascending
        response = test_client.get("/books?sort_by=title&sort_order=asc")
        assert response.status_code == 200
        data = response.json()
        if len(data["books"]) > 1:
            titles = [book["title"] for book in data["books"]]
            assert titles == sorted(titles)
        
        # Sort by published year descending
        response = test_client.get("/books?sort_by=published_year&sort_order=desc")
        assert response.status_code == 200
        data = response.json()
        if len(data["books"]) > 1:
            years = [book["published_year"] for book in data["books"]]
            assert years == sorted(years, reverse=True)
    
    def test_get_book_by_id(self, test_client, sample_book):
        """Test getting a specific book by ID."""
        response = test_client.get(f"/books/{sample_book['id']}")
        assert response.status_code == 200
        
        data = response.json()
        assert data["id"] == sample_book["id"]
        assert data["title"] == sample_book["title"]
        assert "author" in data
    
    def test_get_book_not_found(self, test_client):
        """Test getting a non-existent book."""
        response = test_client.get("/books/99999")
        assert response.status_code == 404
        assert "Book not found" in response.json()["detail"]
    
    def test_update_book_success(self, test_client, auth_headers, sample_book):
        """Test successful book update."""
        update_data = {
            "title": "Updated Test Book",
            "description": "Updated description",
            "price": 29.99
        }
        
        response = test_client.put(f"/books/{sample_book['id']}", json=update_data, headers=auth_headers)
        assert response.status_code == 200
        
        data = response.json()
        assert data["title"] == "Updated Test Book"
        assert data["description"] == "Updated description"
        assert data["price"] == 29.99
        assert data["id"] == sample_book["id"]
    
    def test_update_book_not_found(self, test_client, auth_headers):
        """Test updating a non-existent book."""
        update_data = {"title": "Updated Title"}
        response = test_client.put("/books/99999", json=update_data, headers=auth_headers)
        assert response.status_code == 404
        assert "Book not found" in response.json()["detail"]
    
    def test_delete_book_success(self, test_client, auth_headers, sample_book):
        """Test successful book deletion."""
        response = test_client.delete(f"/books/{sample_book['id']}", headers=auth_headers)
        assert response.status_code == 200
        assert "deleted successfully" in response.json()["message"]
        
        # Verify book is deleted
        response = test_client.get(f"/books/{sample_book['id']}")
        assert response.status_code == 404
    
    def test_delete_book_not_found(self, test_client, auth_headers):
        """Test deleting a non-existent book."""
        response = test_client.delete("/books/99999", headers=auth_headers)
        assert response.status_code == 404
        assert "Book not found" in response.json()["detail"]
    
    def test_create_book_unauthorized(self, test_client, sample_author):
        """Test creating book without authentication."""
        book_data = {
            "title": "Unauthorized Book",
            "author_id": sample_author["id"],
            "genre": "Fiction",
            "published_year": 2020
        }
        
        response = test_client.post("/books", json=book_data)
        assert response.status_code == 401
    
    def test_update_book_unauthorized(self, test_client, sample_book):
        """Test updating book without authentication."""
        update_data = {"title": "Unauthorized Update"}
        response = test_client.put(f"/books/{sample_book['id']}", json=update_data)
        assert response.status_code == 401
    
    def test_delete_book_unauthorized(self, test_client, sample_book):
        """Test deleting book without authentication."""
        response = test_client.delete(f"/books/{sample_book['id']}")
        assert response.status_code == 401
