from sqlalchemy import create_engine, Column, Integer, String, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

import os

SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./tutor_app.db")

# Handle PostgreSQL requirement for "postgresql://" prefix (SQLAlchemy 1.4+ needs it)
if SQLALCHEMY_DATABASE_URL.startswith("postgres://"):
    SQLALCHEMY_DATABASE_URL = SQLALCHEMY_DATABASE_URL.replace("postgres://", "postgresql://", 1)

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    # SQLite-only argument
    connect_args={"check_same_thread": False} if SQLALCHEMY_DATABASE_URL.startswith("sqlite") else {}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class UserModel(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)

class LessonCache(Base):
    __tablename__ = "lesson_cache"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True)
    stage_id = Column(Integer, index=True) # Index of the learning stage
    lecture_text = Column(Text)
    quiz_data = Column(JSON, nullable=True) # Optional: cached quiz for the lecture

class ClickstreamEvent(Base):
    __tablename__ = "clickstream_events"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True)
    topic = Column(String)
    time_spent = Column(Integer) # in seconds
    attempts = Column(Integer)
    hints_used = Column(Integer)
    skipped = Column(Integer) # Boolean-ish (0/1)
    score = Column(Integer, nullable=True) # Percentage score (0-100)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
