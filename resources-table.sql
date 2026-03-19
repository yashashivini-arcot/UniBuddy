CREATE TABLE resources (
    resource_id INT PRIMARY KEY AUTO_INCREMENT,
    resource_name VARCHAR(100) NOT NULL,
    resource_category VARCHAR(50),   -- Electronics / Lab Materials
    department VARCHAR(100),
    total_quantity INT,
    available_quantity INT
);