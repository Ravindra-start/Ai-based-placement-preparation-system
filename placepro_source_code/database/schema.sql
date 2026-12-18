-- ============================================================
-- AI-Based Placement Preparation and Career Recommendation System
-- database/schema.sql
--
-- Usage:
--   mysql -u <user> -p < database/schema.sql
-- ============================================================

CREATE DATABASE IF NOT EXISTS placement_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE placement_db;

-- ============================================================
-- PHASE 0 — CORE TABLES
-- ============================================================

CREATE TABLE IF NOT EXISTS users (
    id            INT           NOT NULL AUTO_INCREMENT,
    name          VARCHAR(150)  NOT NULL,
    email         VARCHAR(254)  NOT NULL,
    password_hash VARCHAR(255)  NOT NULL,
    student_id    VARCHAR(50)   NOT NULL,
    created_at    DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at    DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    PRIMARY KEY (id),
    UNIQUE KEY uq_users_email      (email),
    UNIQUE KEY uq_users_student_id (student_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


CREATE TABLE IF NOT EXISTS student_profiles (
    id                INT           NOT NULL AUTO_INCREMENT,
    user_id           INT           NOT NULL,
    student_id        VARCHAR(50)   NOT NULL,
    department        VARCHAR(150)  NOT NULL DEFAULT '',
    university        VARCHAR(255)  NOT NULL DEFAULT '',
    education         VARCHAR(255)  NOT NULL DEFAULT '',
    skills            TEXT,
    interests         TEXT,
    career_preference VARCHAR(255)  NOT NULL DEFAULT '',
    created_at        DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at        DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    PRIMARY KEY (id),
    UNIQUE KEY uq_profile_user (user_id),
    CONSTRAINT fk_profile_user
        FOREIGN KEY (user_id)
        REFERENCES users (id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- ============================================================
-- PHASE 2 — RESUME TABLE
-- ============================================================

CREATE TABLE IF NOT EXISTS resumes (
    id                INT           NOT NULL AUTO_INCREMENT,
    user_id           INT           NOT NULL,
    resume_title      VARCHAR(150)  NOT NULL DEFAULT 'My Resume',
    full_name         VARCHAR(150)  NOT NULL DEFAULT '',
    email             VARCHAR(254)  NOT NULL DEFAULT '',
    phone             VARCHAR(30)   NOT NULL DEFAULT '',
    linkedin          VARCHAR(255)  NOT NULL DEFAULT '',
    career_objective  TEXT,
    education         TEXT,
    technical_skills  TEXT,
    projects          TEXT,
    certifications    TEXT,
    achievements      TEXT,
    interests         TEXT,
    created_at        DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at        DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    PRIMARY KEY (id),
    UNIQUE KEY uq_resume_user (user_id),
    CONSTRAINT fk_resume_user
        FOREIGN KEY (user_id)
        REFERENCES users (id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- ============================================================
-- PHASE 3 — JOB ROLES AND ROLE SKILLS
-- ============================================================

-- job_roles: System-defined roles used for skill-match recommendations.
-- This is configuration data, not student data.
CREATE TABLE IF NOT EXISTS job_roles (
    id          INT           NOT NULL AUTO_INCREMENT,
    role_name   VARCHAR(150)  NOT NULL,
    description TEXT,
    created_at  DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (id),
    UNIQUE KEY uq_role_name (role_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- role_skills: Skills required for each job role.
-- skill_name must match canonical names in SKILL_PATTERNS
-- (see services/resume_analyzer_service.py).
CREATE TABLE IF NOT EXISTS role_skills (
    id          INT           NOT NULL AUTO_INCREMENT,
    role_id     INT           NOT NULL,
    skill_name  VARCHAR(100)  NOT NULL,

    PRIMARY KEY (id),
    UNIQUE KEY uq_role_skill (role_id, skill_name),
    CONSTRAINT fk_role_skill_role
        FOREIGN KEY (role_id)
        REFERENCES job_roles (id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- Seed: Job roles (INSERT IGNORE = idempotent, safe to re-run)
INSERT IGNORE INTO job_roles (role_name, description) VALUES
  ('Java Developer',    'Develops enterprise and backend applications using Java.'),
  ('Web Developer',     'Builds responsive, interactive websites using HTML, CSS and JavaScript.'),
  ('Python Developer',  'Develops Python-based applications and web backends.'),
  ('Data Analyst',      'Analyses datasets to generate insights using SQL, Python and Excel.'),
  ('Software Developer','Builds software across domains using Java and Python.');

-- Seed: Java Developer skills
INSERT IGNORE INTO role_skills (role_id, skill_name) SELECT id, 'Java'            FROM job_roles WHERE role_name = 'Java Developer';
INSERT IGNORE INTO role_skills (role_id, skill_name) SELECT id, 'OOP'             FROM job_roles WHERE role_name = 'Java Developer';
INSERT IGNORE INTO role_skills (role_id, skill_name) SELECT id, 'Data Structures' FROM job_roles WHERE role_name = 'Java Developer';
INSERT IGNORE INTO role_skills (role_id, skill_name) SELECT id, 'SQL'             FROM job_roles WHERE role_name = 'Java Developer';
INSERT IGNORE INTO role_skills (role_id, skill_name) SELECT id, 'MySQL'           FROM job_roles WHERE role_name = 'Java Developer';
INSERT IGNORE INTO role_skills (role_id, skill_name) SELECT id, 'Git'             FROM job_roles WHERE role_name = 'Java Developer';

-- Seed: Web Developer skills
INSERT IGNORE INTO role_skills (role_id, skill_name) SELECT id, 'HTML'            FROM job_roles WHERE role_name = 'Web Developer';
INSERT IGNORE INTO role_skills (role_id, skill_name) SELECT id, 'CSS'             FROM job_roles WHERE role_name = 'Web Developer';
INSERT IGNORE INTO role_skills (role_id, skill_name) SELECT id, 'JavaScript'      FROM job_roles WHERE role_name = 'Web Developer';
INSERT IGNORE INTO role_skills (role_id, skill_name) SELECT id, 'Bootstrap'       FROM job_roles WHERE role_name = 'Web Developer';
INSERT IGNORE INTO role_skills (role_id, skill_name) SELECT id, 'SQL'             FROM job_roles WHERE role_name = 'Web Developer';
INSERT IGNORE INTO role_skills (role_id, skill_name) SELECT id, 'Git'             FROM job_roles WHERE role_name = 'Web Developer';

-- Seed: Python Developer skills
INSERT IGNORE INTO role_skills (role_id, skill_name) SELECT id, 'Python'          FROM job_roles WHERE role_name = 'Python Developer';
INSERT IGNORE INTO role_skills (role_id, skill_name) SELECT id, 'SQL'             FROM job_roles WHERE role_name = 'Python Developer';
INSERT IGNORE INTO role_skills (role_id, skill_name) SELECT id, 'Git'             FROM job_roles WHERE role_name = 'Python Developer';
INSERT IGNORE INTO role_skills (role_id, skill_name) SELECT id, 'OOP'             FROM job_roles WHERE role_name = 'Python Developer';
INSERT IGNORE INTO role_skills (role_id, skill_name) SELECT id, 'Flask'           FROM job_roles WHERE role_name = 'Python Developer';

-- Seed: Data Analyst skills
INSERT IGNORE INTO role_skills (role_id, skill_name) SELECT id, 'Python'          FROM job_roles WHERE role_name = 'Data Analyst';
INSERT IGNORE INTO role_skills (role_id, skill_name) SELECT id, 'SQL'             FROM job_roles WHERE role_name = 'Data Analyst';
INSERT IGNORE INTO role_skills (role_id, skill_name) SELECT id, 'Excel'           FROM job_roles WHERE role_name = 'Data Analyst';
INSERT IGNORE INTO role_skills (role_id, skill_name) SELECT id, 'Statistics'      FROM job_roles WHERE role_name = 'Data Analyst';
INSERT IGNORE INTO role_skills (role_id, skill_name) SELECT id, 'MySQL'           FROM job_roles WHERE role_name = 'Data Analyst';

-- Seed: Software Developer skills
INSERT IGNORE INTO role_skills (role_id, skill_name) SELECT id, 'Java'            FROM job_roles WHERE role_name = 'Software Developer';
INSERT IGNORE INTO role_skills (role_id, skill_name) SELECT id, 'Python'          FROM job_roles WHERE role_name = 'Software Developer';
INSERT IGNORE INTO role_skills (role_id, skill_name) SELECT id, 'OOP'             FROM job_roles WHERE role_name = 'Software Developer';
INSERT IGNORE INTO role_skills (role_id, skill_name) SELECT id, 'Data Structures' FROM job_roles WHERE role_name = 'Software Developer';
INSERT IGNORE INTO role_skills (role_id, skill_name) SELECT id, 'SQL'             FROM job_roles WHERE role_name = 'Software Developer';
INSERT IGNORE INTO role_skills (role_id, skill_name) SELECT id, 'Git'             FROM job_roles WHERE role_name = 'Software Developer';


-- ============================================================
-- FUTURE TABLES — PLANNED FOR LATER PHASES
-- ============================================================

-- Phase 4 tables are defined in database/phase4_schema.sql:
--   questions, assessment_attempts, student_responses

-- learning_resources     — Phase 5 — Study materials for personalised prep.
-- chatbot_documents      — Phase 6 — Source documents for RAG chatbot.
-- chatbot_chunks         — Phase 6 — Chunked text for vector retrieval.
