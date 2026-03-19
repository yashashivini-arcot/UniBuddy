CREATE TABLE library_requests (
    request_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    book_id INT,
    request_type VARCHAR(20) CHECK (request_type IN ('borrow', 'reserve')),
    start_date DATE,
    end_date DATE,
    status VARCHAR(20) DEFAULT 'pending',

    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (book_id) REFERENCES books(book_id)
);