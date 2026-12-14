
-- ============================================================
-- Project: E-Commerce Sales Analytics Platform
-- File: 06_create_database_user.sql
-- Purpose: Database user and privilege management
-- Security: Principle of Least Privilege
-- Execute as: MySQL administrator (root)
-- ============================================================


-- 1. Create dedicated application account

CREATE USER 'ecommerce_app'@'localhost'
IDENTIFIED BY RANDOM PASSWORD;


-- 2. Grant limited database privileges

GRANT SELECT, INSERT
ON ecommerce_analytics.*
TO 'ecommerce_app'@'localhost';


-- 3. Verify granted privileges

SHOW GRANTS FOR 'ecommerce_app'@'localhost';
