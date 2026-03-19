CREATE TABLE books (
    book_id INT PRIMARY KEY AUTO_INCREMENT,
    book_title VARCHAR(150) NOT NULL,
    author VARCHAR(100),
    department VARCHAR(100),
    category VARCHAR(50),
    total_copies INT,
    available_copies INT
);