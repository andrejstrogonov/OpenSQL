-- CREATE DATABASE
CREATE DATABASE demo_db;
USE demo_db;

-- CREATE TABLE with UUIDv7 for indexing
CREATE TABLE users (
    id BINARY(16) PRIMARY KEY DEFAULT (UUID_TO_BIN(UUID())),
    name VARCHAR(100)
);

CREATE TABLE orders (
    id BINARY(16) PRIMARY KEY DEFAULT (UUID_TO_BIN(UUID())),
    user_id BINARY(16),
    amount DECIMAL(10,2),
    INDEX idx_user_id (user_id)
);

CREATE TABLE products (
    id BINARY(16) PRIMARY KEY DEFAULT (UUID_TO_BIN(UUID())),
    order_id BINARY(16),
    product_name VARCHAR(100),
    INDEX idx_order_id (order_id)
);

-- INSERT sample data
INSERT INTO users (name) VALUES ('Alice'), ('Bob'), ('Charlie');
INSERT INTO orders (user_id, amount) VALUES 
    ((SELECT id FROM users WHERE name='Alice'), 100.00),
    ((SELECT id FROM users WHERE name='Bob'), 200.00);
INSERT INTO products (order_id, product_name) VALUES
    ((SELECT id FROM orders LIMIT 1), 'Laptop');

-- SELECT with AS, LEFT JOIN, RIGHT JOIN
SELECT 
    u.name AS user_name,
    o.amount AS order_amount,
    p.product_name AS product
FROM users u
LEFT JOIN orders o ON u.id = o.user_id
LEFT JOIN products p ON o.id = p.order_id;

SELECT 
    u.name AS user_name,
    o.amount AS order_amount
FROM orders o
RIGHT JOIN users u ON o.user_id = u.id;
