from sqlalchemy import Column, Integer, String, DateTime, Text, JSON
from datetime import datetime
from .connection import Base


class Job(Base):
    """Database model for article generation jobs."""
    __tablename__ = "jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String(36), unique=True, index=True, nullable=False)
    status = Column(String(20), nullable=False, default="pending")  # pending, running, completed, failed
    topic = Column(String(500), nullable=False)
    target_word_count = Column(Integer, nullable=False, default=1500)
    language = Column(String(10), nullable=False, default="en")
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    completed_at = Column(DateTime, nullable=True)
    
    # JSON fields for storing intermediate and final results
    serp_data = Column(JSON, nullable=True)  # SERPAnalysis data
    outline_data = Column(JSON, nullable=True)  # ArticleOutline data
    article_data = Column(JSON, nullable=True)  # GeneratedArticle data
    validation_data = Column(JSON, nullable=True)  # ValidationReport data
    
    # Error tracking
    error_message = Column(Text, nullable=True)
    error_phase = Column(String(50), nullable=True)  # research, analysis, outline, writing, validation
    
    def __repr__(self):
        return f"<Job(job_id='{self.job_id}', status='{self.status}', topic='{self.topic}')>"
