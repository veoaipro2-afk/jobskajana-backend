from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()


class Application(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, nullable=False)
    status = Column(String(50), default="pending")
    resume_used = Column(String(1))
    applied_at = Column(DateTime, default=datetime.utcnow)
    employer_reply = Column(Text)
    notes = Column(Text)