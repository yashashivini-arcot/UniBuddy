CREATE TABLE users 
(user_id INT PRIMARY KEY AUTO_INCREMENT,username VARCHAR(50) UNIQUE NOT NULL,password VARCHAR(100) NOT NULL,
role VARCHAR(20) CHECK (role IN ('student', 'coordinator', 'admin')),name VARCHAR(100),department VARCHAR(100));