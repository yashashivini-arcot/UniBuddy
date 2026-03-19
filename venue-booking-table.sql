CREATE TABLE venue_bookings (
  booking_id INT PRIMARY KEY AUTO_INCREMENT,
  user_id INT,
  venue_id INT,
  event_name VARCHAR(150),
  event_type VARCHAR(50),
  department VARCHAR(100),
  booking_date DATE,
  start_time TIME,
  end_time TIME,
  permission_declared BOOLEAN,
  status ENUM('Pending','Approved','Rejected') DEFAULT 'Pending',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(user_id),
  FOREIGN KEY (venue_id) REFERENCES venues(venue_id)
);
