from celery import Celery
from db.database import SessionLocal
from models.job import Job
from agent.classifier import classify_job
from agent.matcher import match_resume
from agent.decision import calculate_priority
from services.job_fetcher import fetch_jobs_from_indeed
import os

celery_app = Celery("job_agent", broker=os.getenv("REDIS_URL", "redis://localhost:6379"))


@celery_app.task
def fetch_and_classify_jobs():
    db = SessionLocal()
    try:
        jobs_data = fetch_jobs_from_indeed()
        
        for job_data in jobs_data:
            existing = db.query(Job).filter(Job.link == job_data["link"]).first()
            if not existing:
                category = classify_job(job_data["title"], job_data["description"])
                resume = match_resume(job_data["description"])
                priority_score = calculate_priority(
                    job_data["title"],
                    job_data["description"],
                    job_data.get("location", "")
                )
                
                new_job = Job(
                    title=job_data["title"],
                    company=job_data.get("company", "Unknown"),
                    location=job_data.get("location", "Remote"),
                    description=job_data["description"],
                    link=job_data["link"],
                    category=category,
                    resume_selected=resume,
                )
                db.add(new_job)
        
        db.commit()
        return {"status": "completed"}
    finally:
        db.close()


@celery_app.task
def daily_profile_boost():
    pass