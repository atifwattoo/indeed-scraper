from sqlalchemy import Column, Integer, String, Text, UniqueConstraint
from .db import Base

class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(256), nullable=False)
    company = Column(String(256))
    location = Column(String(256))
    date_posted = Column(String(64))
    summary = Column(Text)
    job_url = Column(String(512), unique=True)

    __table_args__ = (UniqueConstraint("job_url", name="uq_job_url"),)
