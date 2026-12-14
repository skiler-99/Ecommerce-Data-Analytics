-- ========================================================
-- Project: E-Commerce Sales Analytics Platform
-- File: 02_create_tables.sql
-- Purpose: Physical realtional table definitions
-- Database: ecommerce_analytics
-- Engine: InnoDB
-- MySQL Server: 8.0.44
-- ========================================================

USE ecommerce_analytics

-- ============================================================
-- 1. CATEGORY TRANSLATION
-- Grain: One Portuguese product category
-- Expected records: 73
-- Columns: 3
-- ============================================================

CREATE TABLE category_translation (

    product_category_name
        VARCHAR(255)
        COLLATE utf8mb4_0900_bin
        NOT NULL,

    product_category_name_english
        VARCHAR(255)
        COLLATE utf8mb4_0900_bin
        NOT NULL,

    translation_source
        VARCHAR(32)
        COLLATE utf8mb4_0900_bin
        NOT NULL,

    PRIMARY KEY (product_category_name),

    CONSTRAINT uq_category_english
        UNIQUE (product_category_name_english),

    CONSTRAINT chk_category_source
        CHECK (
            translation_source IN (
                'olist_original',
                'manual_supplement'
            )
        )

) ENGINE = InnoDB
  DEFAULT CHARACTER SET = utf8mb4
  COLLATE = utf8mb4_0900_ai_ci;


-- ============================================================
-- 2. GEOLOCATION ZIP LOOKUP
-- Grain: One standardized geographical ZIP prefix
-- Expected records: 19015
-- Columns: 29
-- ============================================================

CREATE TABLE geolocation_zip_lookup (

    -- Primary identifier
    geolocation_zip_prefix_standardized
        CHAR(5)
        COLLATE utf8mb4_0900_bin
        NOT NULL,

    -- Observation statistics
    total_observations INT NOT NULL,
    valid_observations INT NOT NULL,
    suspicious_observations INT NOT NULL,
    valid_coordinate_percentage DOUBLE NOT NULL,

    -- State reference
    reference_state CHAR(2) NOT NULL,
    state_observation_count INT NOT NULL,
    state_confidence_percentage DOUBLE NOT NULL,
    flag_zip_state_conflict BOOLEAN NOT NULL,
    flag_state_tie BOOLEAN NOT NULL,

    -- City reference
    reference_city VARCHAR(255) NULL,
    city_observation_count INT NULL,
    city_confidence_percentage DOUBLE NULL,
    flag_zip_city_ambiguity BOOLEAN NOT NULL,
    flag_city_tie BOOLEAN NOT NULL,

    -- Representative coordinates
    reference_latitude DOUBLE NULL,
    reference_longitude DOUBLE NULL,
    reference_coordinate_count INT NOT NULL,
    flag_no_reference_coordinates BOOLEAN NOT NULL,
    coordinate_support_percentage DOUBLE NOT NULL,

    -- Spatial dispersion statistics
    mean_distance_km DOUBLE NULL,
    median_distance_km DOUBLE NULL,
    p95_distance_km DOUBLE NULL,
    max_distance_km DOUBLE NULL,

    -- Geographical quality and analytical eligibility
    flag_limited_coordinate_support BOOLEAN NOT NULL,
    flag_high_spatial_dispersion BOOLEAN NOT NULL,
    flag_low_coordinate_support BOOLEAN NOT NULL,
    has_geographical_quality_issue BOOLEAN NOT NULL,
    is_valid_distance_analysis BOOLEAN NOT NULL,

    -- Primary key
    PRIMARY KEY (
        geolocation_zip_prefix_standardized
    ),

    -- Observation count integrity
    CONSTRAINT chk_geo_observation_counts
        CHECK (
            total_observations > 0
            AND valid_observations >= 0
            AND suspicious_observations >= 0
            AND total_observations =
                valid_observations + suspicious_observations
        ),

    -- Percentage integrity
    CONSTRAINT chk_geo_percentage_ranges
        CHECK (
            valid_coordinate_percentage BETWEEN 0 AND 100
            AND state_confidence_percentage BETWEEN 0 AND 100
            AND city_confidence_percentage BETWEEN 0 AND 100
            AND coordinate_support_percentage BETWEEN 0 AND 100
        ),

    -- Boolean domain integrity
    CONSTRAINT chk_geo_boolean_values
        CHECK (
            flag_zip_state_conflict IN (0, 1)
            AND flag_state_tie IN (0, 1)
            AND flag_zip_city_ambiguity IN (0, 1)
            AND flag_city_tie IN (0, 1)
            AND flag_no_reference_coordinates IN (0, 1)
            AND flag_limited_coordinate_support IN (0, 1)
            AND flag_high_spatial_dispersion IN (0, 1)
            AND flag_low_coordinate_support IN (0, 1)
            AND has_geographical_quality_issue IN (0, 1)
            AND is_valid_distance_analysis IN (0, 1)
        )

) ENGINE = InnoDB
  DEFAULT CHARACTER SET = utf8mb4
  COLLATE = utf8mb4_0900_ai_ci;