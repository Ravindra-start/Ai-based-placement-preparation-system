-- ============================================================
-- AI-Based Placement Preparation and Career Recommendation System
-- database/phase5_schema.sql
--
-- Phase 5 — Personalised Preparation
--
-- This file adds ONE table: student_target_roles
-- Purpose: Store the student's chosen target job role persistently.
--
-- The personalised preparation plan itself is computed dynamically
-- from existing data (resume skills, skill gap, assessment history).
-- No plan rows are stored because the plan is recalculated on each
-- page visit from live data.
--
-- Usage (apply after schema.sql and phase4_schema.sql):
--   mysql -u root -h 127.0.0.1 -P 3307 placement_db < database/phase5_schema.sql
-- ============================================================

USE placement_db;

-- ============================================================
-- student_target_roles
-- One row per user: the job role the student is currently targeting.
-- role_id references job_roles.id  (Phase 3 table).
-- ============================================================

CREATE TABLE IF NOT EXISTS student_target_roles (
    id         INT      NOT NULL AUTO_INCREMENT,
    user_id    INT      NOT NULL,
    role_id    INT      NOT NULL,
    selected_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    PRIMARY KEY (id),
    UNIQUE KEY uq_target_user (user_id),          -- one target role per student

    CONSTRAINT fk_target_user
        FOREIGN KEY (user_id)
        REFERENCES users (id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    CONSTRAINT fk_target_role
        FOREIGN KEY (role_id)
        REFERENCES job_roles (id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
