import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql://username:password@localhost:5432/book_management")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-here")
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379")
    
    # Predefined genres
    VALID_GENRES = [
        "Fiction", "Non-Fiction", "Science", "History", "Biography", 
        "Mystery", "Romance", "Fantasy", "Science Fiction", "Thriller",
        "Horror", "Adventure", "Comedy", "Drama", "Poetry", "Philosophy",
        "Religion", "Self-Help", "Business", "Technology", "Art", "Music"
    ]

settings = Settings()
