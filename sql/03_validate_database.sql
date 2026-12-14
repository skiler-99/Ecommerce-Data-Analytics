
-- ============================================================
-- Project: E-Commerce Sales Analytics Platform
-- File: 03_validate_database.sql
-- Purpose: Database schema and data integrity validation
-- MySQL Server: 8.0.44
-- ============================================================

USE ecommerce_analytics;


-- ============================================================
-- SECTION 1: PHYSICAL SCHEMA VALIDATION
-- ============================================================

-- 1.1 Verify database configuration

SELECT
    SCHEMA_NAME,
    DEFAULT_CHARACTER_SET_NAME,
    DEFAULT_COLLATION_NAME
FROM information_schema.SCHEMATA
WHERE SCHEMA_NAME = 'ecommerce_analytics';


-- 1.2 Verify active database

SELECT DATABASE() AS active_database;


-- 1.3 Verify table inventory

SHOW TABLES;


-- 1.4 Verify total tables
-- Expected: 10

SELECT COUNT(*) AS total_tables
FROM information_schema.TABLES
WHERE TABLE_SCHEMA = 'ecommerce_analytics'
    AND TABLE_TYPE = 'BASE TABLE';


-- 1.5 Verify total columns
-- Expected: 195

SELECT COUNT(*) AS total_columns
FROM information_schema.COLUMNS
WHERE TABLE_SCHEMA = 'ecommerce_analytics';


-- 1.6 Verify table storage engines and collations
-- Expected: InnoDB, utf8mb4_0900_ai_ci

SELECT
    TABLE_NAME,
    ENGINE,
    TABLE_COLLATION
FROM information_schema.TABLES
WHERE TABLE_SCHEMA = 'ecommerce_analytics'
    AND TABLE_TYPE = 'BASE TABLE'
ORDER BY TABLE_NAME;


-- 1.7 Verify constraint counts
-- Expected:
-- PRIMARY KEY: 10
-- FOREIGN KEY: 10
-- UNIQUE: 2
-- CHECK: 22

SELECT
    CONSTRAINT_TYPE,
    COUNT(*) AS total_constraints
FROM information_schema.TABLE_CONSTRAINTS
WHERE CONSTRAINT_SCHEMA = 'ecommerce_analytics'
GROUP BY CONSTRAINT_TYPE;


-- 1.8 Verify foreign key relationships
-- Expected: 10 relationships

SELECT
    TABLE_NAME AS child_table,
    COLUMN_NAME AS child_column,
    REFERENCED_TABLE_NAME AS parent_table,
    REFERENCED_COLUMN_NAME AS parent_column
FROM information_schema.KEY_COLUMN_USAGE
WHERE TABLE_SCHEMA = 'ecommerce_analytics'
    AND REFERENCED_TABLE_NAME IS NOT NULL
ORDER BY TABLE_NAME, COLUMN_NAME;


-- 1.9 Verify column nullability
-- Expected: NO = 143, YES = 52

SELECT
    IS_NULLABLE,
    COUNT(*) AS total_columns
FROM information_schema.COLUMNS
WHERE TABLE_SCHEMA = 'ecommerce_analytics'
GROUP BY IS_NULLABLE;


-- 1.10 Verify geographical surrogate primary key

SELECT
    COLUMN_NAME,
    COLUMN_TYPE,
    COLUMN_KEY,
    EXTRA
FROM information_schema.COLUMNS
WHERE TABLE_SCHEMA = 'ecommerce_analytics'
    AND TABLE_NAME = 'geolocation'
    AND COLUMN_NAME = 'geolocation_id';


-- ============================================================
-- SECTION 2: POST-INGESTION DATA VALIDATION
-- To be implemented in Step 5.6
-- ============================================================
