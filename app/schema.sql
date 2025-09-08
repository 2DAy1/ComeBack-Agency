-- Simple database schema for Book Management System

-- Create users table
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create authors table
CREATE TABLE IF NOT EXISTS authors (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create books table
CREATE TABLE IF NOT EXISTS books (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    author_id INTEGER NOT NULL REFERENCES authors(id) ON DELETE CASCADE,
    genre VARCHAR(50) NOT NULL,
    published_year INTEGER NOT NULL CHECK (published_year >= 1800 AND published_year <= 2024),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Simple indexes
CREATE INDEX IF NOT EXISTS idx_books_author_id ON books(author_id);
CREATE INDEX IF NOT EXISTS idx_books_genre ON books(genre);

-- Insert sample data
INSERT INTO users (username, email, hashed_password) 
VALUES ('admin', 'admin@test.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/8Kz8Kz2')
ON CONFLICT (username) DO NOTHING;

INSERT INTO authors (name) VALUES
('J.K. Rowling'),
('George Orwell'),
('Isaac Asimov')
ON CONFLICT DO NOTHING;

INSERT INTO books (title, author_id, genre, published_year) VALUES
('Harry Potter', 1, 'Fantasy', 1997),
('1984', 2, 'Science Fiction', 1949),
('Foundation', 3, 'Science Fiction', 1951)
ON CONFLICT DO NOTHING;
