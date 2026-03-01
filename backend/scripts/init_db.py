"""Database initialization script."""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine
from app.core.config import settings
from app.models.user import Base


def init_db():
    """Initialize database with all tables."""
    engine = create_engine(settings.SQLALCHEMY_DATABASE_URI)
    Base.metadata.create_all(bind=engine)
    print("✅ Database initialized successfully!")
    print(f"   Server: {settings.POSTGRES_SERVER}")
    print(f"   Database: {settings.POSTGRES_DB}")


if __name__ == "__main__":
    init_db()
