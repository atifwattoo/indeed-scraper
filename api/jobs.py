from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional
from sqlalchemy.orm import Session
from database.db import get_db
from database.models import Job
from scraper.indeed_scraper import scrape_indeed_jobs

router = APIRouter(prefix="/jobs", tags=["Jobs"])

@router.post("/scrape")
def scrape_jobs(position: str, location: str, days: int = 7, max_pages: int = 5, db: Session = Depends(get_db)):
    jobs = scrape_indeed_jobs(position, location, days, max_pages)
    if not jobs:
        raise HTTPException(status_code=404, detail="No jobs found")

    inserted = 0
    for job in jobs:
        exists = db.query(Job).filter(Job.job_url == job["job_url"]).first()
        if exists:
            continue
        db.add(Job(**job))
        inserted += 1
    db.commit()
    return {"message": f"Scraped {len(jobs)} jobs, inserted {inserted} new ones."}

@router.get("/", response_model=List[dict])
def list_jobs(
    position: Optional[str] = Query(None),
    city: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    q = db.query(Job)
    if position:
        q = q.filter(Job.title.ilike(f"%{position}%"))
    if city:
        q = q.filter(Job.location.ilike(f"%{city}%"))
    return [j.__dict__ for j in q.all()]

@router.get("/{job_id}")
def get_job(job_id: int, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job.__dict__

@router.post("/")
def add_job(job: dict, db: Session = Depends(get_db)):
    if "title" not in job or "job_url" not in job:
        raise HTTPException(status_code=400, detail="Missing required fields")
    exists = db.query(Job).filter(Job.job_url == job["job_url"]).first()
    if exists:
        raise HTTPException(status_code=409, detail="Job already exists")
    new_job = Job(**job)
    db.add(new_job)
    db.commit()
    db.refresh(new_job)
    return new_job.__dict__

@router.put("/{job_id}")
def update_job(job_id: int, data: dict, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    for key, value in data.items():
        if hasattr(job, key):
            setattr(job, key, value)
    db.commit()
    return {"message": "Updated successfully", "job": job.__dict__}

@router.delete("/{job_id}")
def delete_job(job_id: int, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    db.delete(job)
    db.commit()
    return {"message": "Deleted successfully"}
