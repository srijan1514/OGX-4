import os
from pathlib import Path
from sqlalchemy import create_engine, event
from sqlalchemy.orm import declarative_base, sessionmaker
from backend.core.config import settings

# Ensure sqlite parent dir exists
db_url = settings.DATABASE_URL
if db_url.startswith("sqlite"):
    # Extract file path
    path_part = db_url.replace("sqlite:///", "")
    Path(path_part).parent.mkdir(parents=True, exist_ok=True)
    connect_args = {"check_same_thread": False}
    engine = create_engine(db_url, connect_args=connect_args)
    
    # Enable WAL mode and foreign keys for SQLite
    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.close()
else:
    # PostgreSQL configuration
    if db_url.startswith("postgres://"):
        db_url = db_url.replace("postgres://", "postgresql://", 1)
    engine = create_engine(db_url, pool_pre_ping=True, pool_size=10, max_overflow=20)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """Create all tables in the database and ensure seed system user exists."""
    from backend import models  # Ensure all models are registered
    from backend.core.security import hash_password
    Base.metadata.create_all(bind=engine)
    
    with SessionLocal() as db:
        guest = db.query(models.User).filter(models.User.id == "guest_user").first()
        if not guest:
            guest = models.User(
                id="guest_user",
                email="guest@vyrox.ai",
                full_name="VYRO-X Guest",
                hashed_password=hash_password("VyroxGuestPass2026!"),
                role="user",
                is_active=True,
            )
            db.add(guest)
            db.commit()
