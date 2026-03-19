CREATE TABLE venues (
 venue_id INT PRIMARY KEY AUTO_INCREMENT,
 venue_name VARCHAR(100) NOT NULL,
 venue_type VARCHAR(50),       -- Seminar Hall / Auditorium / Lab
 block VARCHAR(50),
 capacity INT,
 availability BOOLEAN DEFAULT TRUE
);