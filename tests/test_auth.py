import pytest
from fastapi.testclient import TestClient

class TestAuthentication:
    """Test authentication endpoints."""
    
    def test_register_user_success(self, test_client):
        """Test successful user registration."""
        user_data = {
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "newpassword123"
        }
        
        response = test_client.post("/auth/register", json=user_data)
        assert response.status_code == 200
        
        data = response.json()
        assert data["username"] == "newuser"
        assert data["email"] == "newuser@example.com"
        assert "id" in data
        assert "created_at" in data
        assert "password" not in data  # Password should not be returned
    
    def test_register_user_duplicate_username(self, test_client):
        """Test registration with duplicate username."""
        user_data = {
            "username": "duplicateuser",
            "email": "duplicate@example.com",
            "password": "password123"
        }
        
        # First registration should succeed
        response = test_client.post("/auth/register", json=user_data)
        assert response.status_code == 200
        
        # Second registration with same username should fail
        user_data["email"] = "different@example.com"
        response = test_client.post("/auth/register", json=user_data)
        assert response.status_code == 400
        assert "Username already registered" in response.json()["detail"]
    
    def test_register_user_duplicate_email(self, test_client):
        """Test registration with duplicate email."""
        user_data = {
            "username": "user1",
            "email": "duplicate@example.com",
            "password": "password123"
        }
        
        # First registration should succeed
        response = test_client.post("/auth/register", json=user_data)
        assert response.status_code == 200
        
        # Second registration with same email should fail
        user_data["username"] = "user2"
        response = test_client.post("/auth/register", json=user_data)
        assert response.status_code == 400
        assert "Email already registered" in response.json()["detail"]
    
    def test_register_user_invalid_data(self, test_client):
        """Test registration with invalid data."""
        # Test with short username
        user_data = {
            "username": "ab",  # Too short
            "email": "test@example.com",
            "password": "password123"
        }
        response = test_client.post("/auth/register", json=user_data)
        assert response.status_code == 422
        
        # Test with invalid email
        user_data = {
            "username": "validuser",
            "email": "invalid-email",
            "password": "password123"
        }
        response = test_client.post("/auth/register", json=user_data)
        assert response.status_code == 422
        
        # Test with short password
        user_data = {
            "username": "validuser",
            "email": "test@example.com",
            "password": "123"  # Too short
        }
        response = test_client.post("/auth/register", json=user_data)
        assert response.status_code == 422
    
    def test_login_success(self, test_client):
        """Test successful login."""
        # First register a user
        user_data = {
            "username": "loginuser",
            "email": "login@example.com",
            "password": "loginpassword123"
        }
        response = test_client.post("/auth/register", json=user_data)
        assert response.status_code == 200
        
        # Then login
        login_data = {
            "username": "loginuser",
            "password": "loginpassword123"
        }
        response = test_client.post("/auth/login", data=login_data)
        assert response.status_code == 200
        
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
    
    def test_login_invalid_credentials(self, test_client):
        """Test login with invalid credentials."""
        login_data = {
            "username": "nonexistent",
            "password": "wrongpassword"
        }
        response = test_client.post("/auth/login", data=login_data)
        assert response.status_code == 401
        assert "Incorrect username or password" in response.json()["detail"]
    
    def test_protected_endpoint_without_token(self, test_client):
        """Test accessing protected endpoint without token."""
        response = test_client.post("/books", json={})
        assert response.status_code == 401
    
    def test_protected_endpoint_with_invalid_token(self, test_client):
        """Test accessing protected endpoint with invalid token."""
        headers = {"Authorization": "Bearer invalid_token"}
        response = test_client.post("/books", json={}, headers=headers)
        assert response.status_code == 401
    
    def test_protected_endpoint_with_valid_token(self, test_client, auth_headers):
        """Test accessing protected endpoint with valid token."""
        # This should work since we have valid auth headers
        author_data = {
            "name": "Test Author",
            "biography": "Test biography"
        }
        response = test_client.post("/authors", json=author_data, headers=auth_headers)
        assert response.status_code == 200
