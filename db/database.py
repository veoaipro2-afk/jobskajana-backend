import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models.job import Base

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///job_agent.db")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    Base.metadata.create_all(bind=engine)