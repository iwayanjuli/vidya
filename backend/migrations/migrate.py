"""Database migration manager for VIDYA (PostgreSQL & SQLite)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import text
from app.db.session import Base, engine
import app.db.models  # noqa: F401 - register all ORM models


def run_migrations() -> None:
    Base.metadata.create_all(bind=engine)
    with engine.begin() as conn:
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS schema_migrations (
                    version VARCHAR(64) PRIMARY KEY,
                    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
        )
        existing = conn.execute(
            text("SELECT version FROM schema_migrations WHERE version = '001_initial_schema'")
        ).fetchone()
        if not existing:
            conn.execute(
                text("INSERT INTO schema_migrations (version) VALUES ('001_initial_schema')")
            )
    print("[VIDYA Migrations] Schema migration 001_initial_schema applied successfully.")


if __name__ == "__main__":
    run_migrations()
