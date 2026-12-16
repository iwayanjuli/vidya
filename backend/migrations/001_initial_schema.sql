-- =============================================================================
-- VIDYA (Virtual Hindu Learning Platform) — Migration 001: Initial Schema
-- Compatible with PostgreSQL 15+ and SQLite 3.38+
-- =============================================================================

CREATE TABLE IF NOT EXISTS schema_migrations (
    version VARCHAR(64) PRIMARY KEY,
    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Core tables are managed declaratively via SQLAlchemy metadata / migrate.py
-- Indices for high-frequency RAG & Learning queries:
-- users(email), users(role)
-- documents(slug), documents(file_hash), documents(category), documents(primary_pillar),
-- documents(verification_status), documents(indexing_status)
-- document_chunks(document_id, chunk_index), document_chunks(pillar), document_chunks(vector_id)
-- conversations(user_id), conversation_messages(conversation_id)
-- learning_topics(pillar, slug), user_topic_progress(user_id, topic_id)
-- assessments(pillar, slug), assessment_attempts(user_id, assessment_id)
-- case_studies(pillar, slug), case_submissions(user_id, case_id)
-- dharma_activities(pillar), dharma_logs(user_id, activity_id)
