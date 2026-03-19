CREATE TABLE venue_requests (
    request_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    venue_id INT,
    event_name VARCHAR(100),
    event_type VARCHAR(50),
    organizing_body VARCHAR(100),
    event_date DATE,
    start_time TIME,
    end_time TIME,
    requirements TEXT,
    declaration BOOLEAN,
    status VARCHAR(20) DEFAULT 'pending',

    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (venue_id) REFERENCES venues(venue_id)
);