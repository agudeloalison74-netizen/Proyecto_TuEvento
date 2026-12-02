import os

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool

from app.config.settings import DATABASE_URL


engine_options = {
    "pool_pre_ping": True,
    "pool_recycle": 3600,
}

# Vercel functions are short-lived and scale horizontally. Avoid keeping a
# per-instance SQLAlchemy pool when connecting through Supabase's transaction
# pooler.
if os.getenv("VERCEL"):
    engine_options["poolclass"] = NullPool

engine = create_engine(DATABASE_URL, **engine_options)


SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


Base = declarative_base()


def get_db():

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()
