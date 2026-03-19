CREATE TABLE library_borrowings (
  borrow_id INT PRIMARY KEY AUTO_INCREMENT,
  user_id INT,
  book_title VARCHAR(150),
  department VARCHAR(100),
  request_type ENUM('Borrow','Reserve'),
  from_date DATE,
  to_date DATE,
  status ENUM('Pending','Approved','Returned') DEFAULT 'Pending',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(user_id)
);
