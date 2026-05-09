from fastapi import FastAPI, HTTPException, Query, Body
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import sqlite3
import os
import uuid

app = FastAPI(title="Job AI Agent API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

import os
DB_PATH = os.environ.get("DATABASE_URL", "job_agent.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT, email TEXT UNIQUE, password TEXT, phone TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS resumes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER, name TEXT, file_name TEXT, is_default INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS custom_websites (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER, name TEXT, url TEXT, search_query TEXT,
        enabled INTEGER DEFAULT 1, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS jobs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT, company TEXT, location TEXT, description TEXT,
        link TEXT UNIQUE, category TEXT DEFAULT "other",
        resume_selected TEXT DEFAULT "A", priority TEXT DEFAULT "low",
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        source TEXT DEFAULT "indeed", platform TEXT DEFAULT "Indeed",
        apply_method TEXT DEFAULT "external", applied INTEGER DEFAULT 0,
        user_id INTEGER DEFAULT 1
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS applications (
        id INTEGER PRIMARY KEY AUTOINCREMENT, job_id INTEGER, user_id INTEGER DEFAULT 1,
        status TEXT DEFAULT "applied", resume_id INTEGER,
        applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    conn.commit()
    conn.close()

init_db()

# Auto-populate sample jobs if database is empty
def seed_sample_jobs():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM jobs")
    count = c.fetchone()[0]
    if count < 5:
        sample_jobs = [
            ("Senior Software Engineer", "Google", "Bangalore, Karnataka", "Looking for experienced software engineer with Python, Java, Go experience", "https://careers.google.com/jobs/123", "software", "google", "Google Careers"),
            ("Backend Developer", "Amazon", "Hyderabad, Telangana", "Backend engineer needed for AWS team", "https://amazon.jobs/job/123", "software", "amazon", "Amazon Jobs"),
            ("Full Stack Developer", "Microsoft", "Pune, Maharashtra", "Full stack developer for Azure team", "https://careers.microsoft.com/job/123", "software", "microsoft", "Microsoft Careers"),
            ("Procurement Manager", "Flipkart", "Bangalore, Karnataka", "Procurement lead for supply chain operations", "https://flipkart.com/careers/job/123", "procurement", "flipkart", "Flipkart Careers"),
            ("Data Analyst", "Walmart", "Gurgaon, Haryana", "Analyze business data and create reports", "https://walmart.com/careers/123", "other", "walmart", "Walmart Careers"),
            ("Mobile Developer (Android)", "Swiggy", "Bangalore, Karnataka", "Build Android apps for food delivery platform", "https://swiggy.com/careers/123", "software", "swiggy", "Swiggy Careers"),
            ("DevOps Engineer", "Paytm", "Noida, UP", "Manage CI/CD pipelines and cloud infrastructure", "https://paytm.com/careers/123", "software", "paytm", "Paytm Careers"),
            ("Remote Backend Engineer", "GitLab", "Remote", "Remote backend developer needed", "https://about.gitlab.com/jobs/123", "remote", "gitlab", "GitLab Jobs"),
            ("Investment Banking Analyst", "Goldman Sachs", "Bangalore, Karnataka", "Financial analysis and modeling", "https://goldmansachs.com/careers/123", "banking", "goldman", "Goldman Sachs"),
            ("Business Analyst", "Accenture", "Chennai, Tamil Nadu", "Business analysis for client projects", "https://accenture.com/careers/123", "other", "accenture", "Accenture"),
            ("Sales Executive", "HDFC Bank", "Mumbai, Maharashtra", "Bank sales and customer acquisition", "https://hdfcbank.com/careers/123", "banking", "hdfc", "HDFC Bank"),
            ("Customer Support Lead", "Zomato", "Gurgaon, Haryana", "Manage customer support team", "https://zomato.com/careers/123", "other", "zomato", "Zomato"),
        ]
        for job in sample_jobs:
            try:
                c.execute("INSERT OR IGNORE INTO jobs (title, company, location, description, link, category, source, platform, user_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1)", job)
            except: pass
        conn.commit()
        print(f"Seeded {len(sample_jobs)} sample jobs")
    conn.close()

seed_sample_jobs()

# Models
class UserCreate(BaseModel):
    name: str
    email: str
    password: str

class LoginRequest(BaseModel):
    email: str
    password: str

class ProfileUpdate(BaseModel):
    name: str
    phone: str

class ResumeCreate(BaseModel):
    name: str
    file_name: str

class CustomWebsiteCreate(BaseModel):
    name: str
    url: str
    search_query: str

class ApplyRequest(BaseModel):
    resume_id: int = 1

# Auth Routes
@app.post("/auth/register")
def register(user: UserCreate):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        c.execute("INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                  (user.name, user.email, user.password))
        conn.commit()
        user_id = c.lastrowid
        token = str(uuid.uuid4())
        return {"success": True, "message": "Registered", "user_id": user_id, "token": token}
    except sqlite3.IntegrityError:
        return {"success": False, "message": "Email already exists"}
    finally:
        conn.close()

@app.post("/auth/login")
def login(req: LoginRequest):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, name FROM users WHERE email=? AND password=?", (req.email, req.password))
    user = c.fetchone()
    conn.close()
    if user:
        token = str(uuid.uuid4())
        return {"success": True, "message": "Logged in", "user_id": user[0], "token": token, "name": user[1]}
    return {"success": False, "message": "Invalid credentials"}

# Profile Routes
@app.get("/profile")
def get_profile(user_id: int = 1):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, name, email, phone FROM users WHERE id=?", (user_id,))
    user = c.fetchone()
    c.execute("SELECT id, name, file_name, is_default FROM resumes WHERE user_id=?", (user_id,))
    resumes = [{"id": r[0], "name": r[1], "file_name": r[2], "is_default": bool(r[3])} for r in c.fetchall()]
    conn.close()
    if user:
        return {"id": user[0], "name": user[1], "email": user[2], "phone": user[3] or "", "resumes": resumes}
    return {"id": 0, "name": "", "email": "", "phone": "", "resumes": []}

@app.put("/profile")
def update_profile(profile: ProfileUpdate, user_id: int = 1):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE users SET name=?, phone=? WHERE id=?", (profile.name, profile.phone, user_id))
    conn.commit()
    conn.close()
    return {"success": True, "message": "Profile updated"}

# Resume Routes
@app.post("/resumes")
def add_resume(resume: ResumeCreate, user_id: int = 1):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO resumes (user_id, name, file_name) VALUES (?, ?, ?)",
              (user_id, resume.name, resume.file_name))
    conn.commit()
    resume_id = c.lastrowid
    conn.close()
    return {"success": True, "id": resume_id}

# Custom Websites Routes
@app.get("/custom-websites")
def get_custom_websites(user_id: int = 1):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, name, url, search_query, enabled FROM custom_websites WHERE user_id=?", (user_id,))
    websites = [{"id": w[0], "name": w[1], "url": w[2], "search_query": w[3], "enabled": bool(w[4])} for w in c.fetchall()]
    conn.close()
    return websites

@app.post("/custom-websites")
def add_custom_website(website: CustomWebsiteCreate, user_id: int = 1):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO custom_websites (user_id, name, url, search_query) VALUES (?, ?, ?, ?)",
              (user_id, website.name, website.url, website.search_query))
    conn.commit()
    website_id = c.lastrowid
    conn.close()
    return {"success": True, "id": website_id}

@app.delete("/custom-websites/{website_id}")
def delete_custom_website(website_id: int, user_id: int = 1):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("DELETE FROM custom_websites WHERE id=? AND user_id=?", (website_id, user_id))
    conn.commit()
    conn.close()
    return {"success": True}

# Job Routes
@app.get("/jobs")
def get_jobs(user_id: int = 1, category: Optional[str] = None, platform: Optional[str] = None):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    query = "SELECT * FROM jobs WHERE user_id=? AND 1=1"
    params = [user_id]
    if category and category != "all":
        query += " AND category=?"
        params.append(category)
    if platform and platform != "all":
        query += " AND platform=?"
        params.append(platform)
    query += " ORDER BY created_at DESC"
    c.execute(query, params)
    jobs = []
    for row in c.fetchall():
        jobs.append({
            "id": row[0], "title": row[1], "company": row[2], "location": row[3],
            "description": row[4], "link": row[5], "category": row[6],
            "resume_selected": row[7], "priority": row[8], "created_at": row[9],
            "source": row[10], "platform": row[11], "apply_method": row[12],
            "applied": bool(row[13])
        })
    conn.close()
    return jobs

@app.post("/jobs/refresh")
def refresh_jobs(user_id: int = 1, platforms: Optional[str] = None):
    from services.job_fetcher import fetch_all_jobs_safe
    jobs_data = fetch_all_jobs_safe()
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    new_count = 0
    for job in jobs_data:
        try:
            c.execute("INSERT OR IGNORE INTO jobs (title, company, location, description, link, category, source, platform, user_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                      (job["title"], job["company"], job["location"], job["description"], job["link"], "other", job["source"], job["platform"], user_id))
            if c.rowcount > 0:
                new_count += 1
        except:
            pass
    conn.commit()
    conn.close()
    return {"success": True, "total": len(jobs_data), "new_jobs": new_count}

@app.post("/jobs/{job_id}/apply")
def apply_to_job(job_id: int, req: ApplyRequest, user_id: int = 1):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE jobs SET applied=1 WHERE id=?", (job_id,))
    c.execute("INSERT INTO applications (job_id, user_id, resume_id) VALUES (?, ?, ?)", (job_id, user_id, req.resume_id))
    conn.commit()
    conn.close()
    return {"success": True, "message": "Applied successfully"}

@app.get("/jobs/{job_id}/whatsapp")
def get_whatsapp(job_id: int, phone: str):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT title, company FROM jobs WHERE id=?", (job_id,))
    job = c.fetchone()
    conn.close()
    if job:
        import urllib.parse
        msg = f"Hi, I'm interested in the {job[0]} at {job[1]}"
        encoded = urllib.parse.quote(msg)
        phone = "".join(filter(str.isdigit, phone))
        if not phone.startswith("91"):
            phone = "91" + phone
        return {"link": f"https://wa.me/{phone}?text={encoded}"}
    return {"link": ""}

@app.get("/stats")
def get_stats(user_id: int = 1):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM jobs WHERE user_id=?", (user_id,))
    total = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM jobs WHERE user_id=? AND applied=1", (user_id,))
    applied = c.fetchone()[0]
    c.execute("SELECT platform, COUNT(*) FROM jobs WHERE user_id=? GROUP BY platform", (user_id,))
    by_platform = {p[0]: p[1] for p in c.fetchall() if p[1] > 0}
    conn.close()
    return {"total_jobs": total, "applied": applied, "by_platform": by_platform}

@app.get("/health")
def health_check():
    return {"status": "ok", "time": datetime.now().isoformat()}

@app.get("/")
def root():
    return {"message": "Job AI Agent API", "endpoints": ["/health", "/auth/register", "/auth/login", "/profile", "/jobs"]}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)