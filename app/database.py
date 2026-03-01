import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Ensure .env is loaded (database.py may be imported before main.py's load_dotenv)
for _p in [
    Path(__file__).resolve().parents[1] / '.env',
    Path(__file__).resolve().parents[2] / '.env',
]:
    if _p.exists():
        load_dotenv(dotenv_path=str(_p))
        break

DATABASE_URL = os.getenv('DATABASE_URL', 'mysql+pymysql://root:12345@localhost/admissionhelpline')

engine = create_engine(
    DATABASE_URL,
    echo=False,
    future=True,
    pool_pre_ping=True,       # reconnect dropped connections
    pool_recycle=1800,        # recycle connections every 30 min
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
