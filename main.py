from fastapi import FastAPI
from database.db import Base, engine
from api.jobs import router as jobs_router

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize app
app = FastAPI(title="Indeed Job Scraper API (PostgreSQL)")

@app.get("/")
def root():
    return {"message": "Indeed FastAPI Scraper is running with PostgreSQL!"}

# Include routes
app.include_router(jobs_router)
