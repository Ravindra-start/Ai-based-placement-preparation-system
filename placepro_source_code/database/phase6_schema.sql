-- ============================================================
-- AI-Based Placement Preparation and Career Recommendation System
-- database/phase6_schema.sql
--
-- Phase 6 — RAG Placement Chatbot
--
-- Creates: chatbot_documents, chatbot_chunks
-- (Referenced as planned in schema.sql comments)
--
-- Usage:
--   mysql -u root -h 127.0.0.1 -P 3307 placement_db < database/phase6_schema.sql
-- ============================================================

USE placement_db;

-- ============================================================
-- chatbot_documents
-- System-defined knowledge-base documents (read-only for students).
-- ============================================================
CREATE TABLE IF NOT EXISTS chatbot_documents (
    id         INT           NOT NULL AUTO_INCREMENT,
    title      VARCHAR(255)  NOT NULL,
    topic      VARCHAR(150)  NOT NULL,
    source     VARCHAR(255)  NOT NULL DEFAULT 'PlacePro Knowledge Base',
    created_at DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (id),
    UNIQUE KEY uq_doc_title (title)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- ============================================================
-- chatbot_chunks
-- Individual text chunks derived from chatbot_documents.
-- Each chunk is a self-contained passage used for retrieval.
-- ============================================================
CREATE TABLE IF NOT EXISTS chatbot_chunks (
    id          INT  NOT NULL AUTO_INCREMENT,
    document_id INT  NOT NULL,
    chunk_index INT  NOT NULL DEFAULT 0,
    chunk_text  TEXT NOT NULL,
    created_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (id),
    UNIQUE KEY uq_chunk (document_id, chunk_index),

    CONSTRAINT fk_chunk_document
        FOREIGN KEY (document_id)
        REFERENCES chatbot_documents (id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
