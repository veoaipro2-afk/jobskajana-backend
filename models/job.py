from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()


class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    company = Column(String(255))
    location = Column(String(255))
    description = Column(Text)
    link = Column(String(500), unique=True)
    category = Column(String(50), default="other")
    resume_selected = Column(String(1), default="A")
    phone = Column(String(20))
    email = Column(String(100))
    priority = Column(String(20), default="low")
    created_at = Column(DateTime, default=datetime.utcnow)
    source = Column(String(50), default="indeed")
    platform = Column(String(50), default="Indeed")
    apply_method = Column(String(20), default="external")
    applied = Column(Boolean, default=False)


class Application(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, nullable=False)
    status = Column(String(50), default="pending")
    resume_used = Column(String(1))
    applied_at = Column(DateTime, default=datetime.utcnow)
    employer_reply = Column(Text)
    notes = Column(Text)