#!/usr/bin/env python
"""Initialize database with pgvector extension."""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import text
from app.core.database import engine


def init_db():
    """Initialize database with required extensions."""
    with engine.connect() as conn:
        # Enable pgvector extension
        print("Enabling pgvector extension...")
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        conn.commit()
        print("✓ pgvector extension enabled")

        # Verify extension
        result = conn.execute(
            text("SELECT extname FROM pg_extension WHERE extname = 'vector'")
        )
        if result.fetchone():
            print("✓ pgvector extension verified")
        else:
            print("✗ Failed to enable pgvector extension")
            return False

    print("\n✓ Database initialization complete!")
    return True


if __name__ == "__main__":
    success = init_db()
    sys.exit(0 if success else 1)

