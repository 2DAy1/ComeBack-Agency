import pytest
from fastapi.testclient import TestClient

class TestAuthors:
    """Test author-related endpoints."""
    
    def test_create_author_success(self, test_client, auth_headers):
        """Test successful author creation."""
        author_data = {
            "name": "New Test Author",
            "biography": "A new test author for testing",
            "birth_year": 1975,
            "nationality": "Test Country"
        }
        
        response = test_client.post("/authors", json=author_data, headers=auth_headers)
        assert response.status_code == 200
        
        data = response.json()
        assert data["name"] == "New Test Author"
        assert data["biography"] == "A new test author for testing"
        assert data["birth_year"] == 1975
        assert data["nationality"] == "Test Country"
        assert "id" in data
        assert "created_at" in data
    
    def test_create_author_invalid_data(self, test_client, auth_headers):
        """Test author creation with invalid data."""
        # Test with invalid birth year
        author_data = {
            "name": "Test Author",
            "birth_year": 1500  # Too old
        }
        response = test_client.post("/authors", json=author_data, headers=auth_headers)
        assert response.status_code == 422
        
        # Test with empty name
        author_data = {
            "name": "",  # Empty name
            "birth_year": 1980
        }
        response = test_client.post("/authors", json=author_data, headers=auth_headers)
        assert response.status_code == 422
    
    def test_get_authors_pagination(self, test_client, sample_author):
        """Test getting authors with pagination."""
        response = test_client.get("/authors?page=1&per_page=5")
        assert response.status_code == 200
        
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1  # Should have at least the sample author
    
    def test_get_author_by_id(self, test_client, sample_author):
        """Test getting a specific author by ID."""
        response = test_client.get(f"/authors/{sample_author['id']}")
        assert response.status_code == 200
        
        data = response.json()
        assert data["id"] == sample_author["id"]
        assert data["name"] == sample_author["name"]
        assert data["biography"] == sample_author["biography"]
    
    def test_get_author_not_found(self, test_client):
        """Test getting a non-existent author."""
        response = test_client.get("/authors/99999")
        assert response.status_code == 404
        assert "Author not found" in response.json()["detail"]
    
    def test_create_author_unauthorized(self, test_client):
        """Test creating author without authentication."""
        author_data = {
            "name": "Unauthorized Author",
            "biography": "Test biography"
        }
        
        response = test_client.post("/authors", json=author_data)
        assert response.status_code == 401
