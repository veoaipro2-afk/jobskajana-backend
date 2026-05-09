import os
import re
import json
from typing import List, Dict
import feedparser
import requests
from bs4 import BeautifulSoup
from datetime import datetime

PLATFORM_CONFIGS = {
    "indeed": {"name": "Indeed", "url": "https://in.indeed.com"},
    "linkedin": {"name": "LinkedIn", "url": "https://www.linkedin.com/jobs"},
    "naukri": {"name": "Naukri", "url": "https://www.naukri.com"},
    "shine": {"name": "Shine", "url": "https://www.shine.com"},
    "monster": {"name": "Monster", "url": "https://www.monsterindia.com"},
    "remoteok": {"name": "Remote OK", "url": "https://remoteok.com"},
    "weworkremotely": {"name": "WeWorkRemotely", "url": "https://weworkremotely.com"},
    "internshala": {"name": "Internshala", "url": "https://internshala.com"},
    "foundit": {"name": "Foundit", "url": "https://www.foundit.in"},
}

CUSTOM_WEBSITES = []

def fetch_indeed_jobs() -> List[Dict]:
    jobs = []
    try:
        rss_urls = [
            "https://in.indeed.com/rss?q=software+engineer",
            "https://in.indeed.com/rss?q=banking",
            "https://in.indeed.com/rss?q=procurement",
            "https://in.indeed.com/rss?q=remote",
        ]
        for rss_url in rss_urls:
            feed = feedparser.parse(rss_url)
            for entry in feed.entries[:15]:
                jobs.append({
                    "title": entry.get("title", "No Title").replace(" - Indeed", "").strip(),
                    "link": entry.get("link", ""),
                    "description": entry.get("summary", "")[:500],
                    "company": extract_company(entry.get("title", "")),
                    "location": "India",
                    "source": "indeed",
                    "platform": "Indeed",
                })
    except Exception as e:
        print(f"Indeed Error: {e}")
    return jobs[:30]

def fetch_remoteok_jobs() -> List[Dict]:
    jobs = []
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        keywords = ["dev", "engineer", "manager", "design", "marketing"]
        for keyword in keywords:
            url = f"https://remoteok.com/api?q={keyword}"
            response = requests.get(url, headers=headers, timeout=10)
            if response.status_code == 200:
                data = response.json()
                for item in data[:15]:
                    if item.get("position"):
                        jobs.append({
                            "title": item.get("position", ""),
                            "link": f"https://remoteok.com/jobs/{item.get('id', '')}",
                            "description": f"{item.get('company', '')} - {item.get('tags', [])}",
                            "company": item.get("company", "Remote"),
                            "location": "Remote",
                            "source": "remoteok",
                            "platform": "Remote OK",
                        })
    except Exception as e:
        print(f"RemoteOK Error: {e}")
    return jobs[:30]

def fetch_naukri_jobs() -> List[Dict]:
    jobs = []
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        keywords = ["software", "banking", "procurement", "sales", "support"]
        for keyword in keywords:
            url = f"https://www.naukri.com/jobs/search?q={keyword}"
            response = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.content, "html.parser")
            for item in soup.select(".jobTuple")[:10]:
                title_elem = item.select_one(".title")
                company_elem = item.select_one(".companyInfo")
                if title_elem:
                    jobs.append({
                        "title": title_elem.text.strip(),
                        "link": title_elem.get("href", ""),
                        "description": f"Job from Naukri - {keyword}",
                        "company": company_elem.text.strip() if company_elem else "Company",
                        "location": "India",
                        "source": "naukri",
                        "platform": "Naukri",
                    })
    except Exception as e:
        print(f"Naukri Error: {e}")
    return jobs[:30]

def fetch_shine_jobs() -> List[Dict]:
    jobs = []
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        keywords = ["software", "banking", "remote"]
        for keyword in keywords:
            url = f"https://www.shine.com/job-search/?q={keyword}"
            response = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.content, "html.parser")
            for item in soup.select(".job-card")[:10]:
                title_elem = item.select_one(".job-title")
                if title_elem:
                    jobs.append({
                        "title": title_elem.text.strip(),
                        "link": title_elem.get("href", ""),
                        "description": f"Job from Shine - {keyword}",
                        "company": "Company",
                        "location": "India",
                        "source": "shine",
                        "platform": "Shine",
                    })
    except Exception as e:
        print(f"Shine Error: {e}")
    return jobs[:30]

def fetch_internshala_jobs() -> List[Dict]:
    jobs = []
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        keywords = ["software", "web", "data"]
        for keyword in keywords:
            url = f"https://internshala.com/internships/{keyword}-internship"
            response = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.content, "html.parser")
            for item in soup.select(".individual_internship")[:10]:
                title_elem = item.select_one(".heading_4_5")
                if title_elem:
                    jobs.append({
                        "title": title_elem.text.strip(),
                        "link": "https://internshala.com" + (item.select_one("a")["href"] if item.select_one("a") else ""),
                        "description": f"Internship - {keyword}",
                        "company": item.select_one(".company-name").text.strip() if item.select_one(".company-name") else "Company",
                        "location": "Remote/India",
                        "source": "internshala",
                        "platform": "Internshala",
                    })
    except Exception as e:
        print(f"Internshala Error: {e}")
    return jobs[:30]

def fetch_monster_jobs() -> List[Dict]:
    jobs = []
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        keywords = ["software", "banking", "sales"]
        for keyword in keywords:
            url = f"https://www.monsterindia.com/jobs/search/?keyword={keyword}"
            response = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.content, "html.parser")
            for item in soup.select(".job-wrapper")[:10]:
                title_elem = item.select_one(".job-title")
                if title_elem:
                    jobs.append({
                        "title": title_elem.text.strip(),
                        "link": title_elem.get("href", ""),
                        "description": f"Job from Monster - {keyword}",
                        "company": "Company",
                        "location": "India",
                        "source": "monster",
                        "platform": "Monster",
                    })
    except Exception as e:
        print(f"Monster Error: {e}")
    return jobs[:30]

def fetch_foundit_jobs() -> List[Dict]:
    jobs = []
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        keywords = ["software", "manager", "engineer"]
        for keyword in keywords:
            url = f"https://www.foundit.in/job-search?query={keyword}"
            response = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.content, "html.parser")
            for item in soup.select(".job-card")[:10]:
                title_elem = item.select_one(".job-title")
                if title_elem:
                    jobs.append({
                        "title": title_elem.text.strip(),
                        "link": title_elem.get("href", ""),
                        "description": f"Job from Foundit - {keyword}",
                        "company": "Company",
                        "location": "India",
                        "source": "foundit",
                        "platform": "Foundit",
                    })
    except Exception as e:
        print(f"Foundit Error: {e}")
    return jobs[:30]

def fetch_all_jobs() -> List[Dict]:
    all_jobs = []
    seen_links = set()
    
    print("Fetching jobs from Indeed...")
    all_jobs.extend(fetch_indeed_jobs())
    
    print("Fetching jobs from Remote OK...")
    all_jobs.extend(fetch_remoteok_jobs())
    
    print("Fetching jobs from Naukri...")
    all_jobs.extend(fetch_naukri_jobs())
    
    print("Fetching jobs from Shine...")
    all_jobs.extend(fetch_shine_jobs())
    
    print("Fetching jobs from Monster...")
    all_jobs.extend(fetch_monster_jobs())
    
    # Remove duplicates
    unique_jobs = []
    for job in all_jobs:
        if job["link"] not in seen_links and job["link"]:
            seen_links.add(job["link"])
            unique_jobs.append(job)
    
    return unique_jobs[:100]

def extract_company(title: str) -> str:
    parts = title.split(" - ")
    if len(parts) > 1:
        return parts[-1].strip()
    return "Company"

def create_quick_apply_message(job: Dict) -> str:
    return f"Dear Hiring Manager,\n\nI am interested in the {job.get('title', 'position')} at {job.get('company', 'your company')}.\n\nPlease find my resume attached.\n\nBest regards"

def get_fallback_jobs() -> List[Dict]:
    sample_jobs = [
        {"title": "Senior Software Engineer", "company": "Google", "location": "Bangalore, Karnataka", "link": "https://careers.google.com/jobs/results/123456", "description": "Looking for experienced software engineer with Python, Java, Go experience", "source": "google", "platform": "Google Careers"},
        {"title": "Backend Developer", "company": "Amazon", "location": "Hyderabad, Telangana", "link": "https://amazon.jobs/en/jobs/123456", "description": "Backend engineer needed for AWS team", "source": "amazon", "platform": "Amazon Jobs"},
        {"title": "Full Stack Developer", "company": "Microsoft", "location": "Pune, Maharashtra", "link": "https://careers.microsoft.com/students", "description": "Full stack developer for Azure team", "source": "microsoft", "platform": "Microsoft Careers"},
        {"title": "Procurement Manager", "company": "Flipkart", "location": "Bangalore, Karnataka", "link": "https://flipkart.com/careers", "description": "Procurement lead for supply chain operations", "source": "flipkart", "platform": "Flipkart Careers"},
        {"title": "Data Analyst", "company": "Walmart", "location": "Gurgaon, Haryana", "link": "https://careers.walmart.com", "description": "Analyze business data and create reports", "source": "walmart", "platform": "Walmart Careers"},
        {"title": "Mobile Developer (Android)", "company": "Swiggy", "location": "Bangalore, Karnataka", "link": "https://careers.swiggy.com", "description": "Build Android apps for food delivery platform", "source": "swiggy", "platform": "Swiggy Careers"},
        {"title": "DevOps Engineer", "company": "Paytm", "location": "Noida, UP", "link": "https://paytm.com/careers", "description": "Manage CI/CD pipelines and cloud infrastructure", "source": "paytm", "platform": "Paytm Careers"},
        {"title": "Product Manager", "company": "Cred", "location": "Bangalore, Karnataka", "link": "https://cred.club/careers", "description": "Lead product development for financial app", "source": "cred", "platform": "Cred Careers"},
        {"title": "Machine Learning Engineer", "company": "Meesho", "location": "Bangalore, Karnataka", "link": "https://meesho.com/careers", "description": "Build ML models for e-commerce recommendations", "source": "meesho", "platform": "Meesho Careers"},
        {"title": "Remote Backend Engineer", "company": "GitLab", "location": "Remote", "link": "https://about.gitlab.com/jobs", "description": "Remote backend developer needed", "source": "gitlab", "platform": "GitLab Jobs"},
        {"title": "Remote Frontend Developer", "company": "GitHub", "location": "Remote", "link": "https://careers.github.com", "description": "Work from anywhere on GitHub features", "source": "github", "platform": "GitHub Careers"},
        {"title": "Investment Banking Analyst", "company": "Goldman Sachs", "location": "Bangalore, Karnataka", "link": "https://goldmansachs.com/careers", "description": "Financial analysis and modeling", "source": "goldman", "platform": "Goldman Sachs"},
        {"title": "Business Analyst", "company": "Accenture", "location": "Chennai, Tamil Nadu", "link": "https://accenture.com/careers", "description": "Business analysis for client projects", "source": "accenture", "platform": "Accenture"},
        {"title": "Sales Executive", "company": "HDFC Bank", "location": "Mumbai, Maharashtra", "link": "https://hdfcbank.com/careers", "description": "Bank sales and customer acquisition", "source": "hdfc", "platform": "HDFC Bank"},
        {"title": "Customer Support Lead", "company": "Zomato", "location": "Gurgaon, Haryana", "link": "https://zomato.com/careers", "description": "Manage customer support team", "source": "zomato", "platform": "Zomato"},
    ]
    return sample_jobs

def fetch_all_jobs_safe() -> List[Dict]:
    jobs = fetch_all_jobs()
    if len(jobs) < 5:
        jobs.extend(get_fallback_jobs())
    return jobs[:100]