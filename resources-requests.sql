CREATE TABLE resource_requests (
    request_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    resource_id INT,
    quantity INT,
    required_date DATE,
    purpose VARCHAR(100),
    status VARCHAR(20) DEFAULT 'pending',

    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (resource_id) REFERENCES resources(resource_id)
);