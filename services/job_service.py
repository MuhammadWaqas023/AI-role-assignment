from typing import Optional, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session
from database.models import Job
from database.connection import SessionLocal
import uuid
import logging

logger = logging.getLogger(__name__)


class JobService:
    """Service for managing article generation jobs in the database."""
    
    def __init__(self):
        """Initialize job service."""
        pass
    
    def create_job(
        self,
        topic: str,
        target_word_count: int = 1500,
        language: str = "en"
    ) -> str:
        """
        Create a new job in the database.
        
        Args:
            topic: Article topic
            target_word_count: Target word count
            language: Language code
            
        Returns:
            Job ID (UUID string)
        """
        db = SessionLocal()
        try:
            job_id = str(uuid.uuid4())
            job = Job(
                job_id=job_id,
                status="pending",
                topic=topic,
                target_word_count=target_word_count,
                language=language
            )
            db.add(job)
            db.commit()
            db.refresh(job)
            
            logger.info(f"Created job {job_id} for topic: {topic}")
            return job_id
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error creating job: {str(e)}")
            raise
        finally:
            db.close()
    
    def get_job(self, job_id: str) -> Optional[Job]:
        """
        Get job by ID.
        
        Args:
            job_id: Job ID
            
        Returns:
            Job object or None if not found
        """
        db = SessionLocal()
        try:
            job = db.query(Job).filter(Job.job_id == job_id).first()
            return job
        finally:
            db.close()
    
    def update_status(self, job_id: str, status: str):
        """
        Update job status.
        
        Args:
            job_id: Job ID
            status: New status (pending, running, completed, failed)
        """
        db = SessionLocal()
        try:
            job = db.query(Job).filter(Job.job_id == job_id).first()
            if job:
                job.status = status
                job.updated_at = datetime.utcnow()
                if status == "completed":
                    job.completed_at = datetime.utcnow()
                db.commit()
                logger.info(f"Updated job {job_id} status to: {status}")
        except Exception as e:
            db.rollback()
            logger.error(f"Error updating job status: {str(e)}")
            raise
        finally:
            db.close()
    
    def save_serp_data(self, job_id: str, serp_data: Dict[str, Any]):
        """Save SERP analysis data to job."""
        self._save_data(job_id, "serp_data", serp_data)
    
    def save_outline_data(self, job_id: str, outline_data: Dict[str, Any]):
        """Save outline data to job."""
        self._save_data(job_id, "outline_data", outline_data)
    
    def save_article_data(self, job_id: str, article_data: Dict[str, Any]):
        """Save generated article data to job."""
        self._save_data(job_id, "article_data", article_data)
    
    def save_validation_data(self, job_id: str, validation_data: Dict[str, Any]):
        """Save validation report data to job."""
        self._save_data(job_id, "validation_data", validation_data)
    
    def save_error(self, job_id: str, error_message: str, error_phase: str):
        """
        Save error information and mark job as failed.
        
        Args:
            job_id: Job ID
            error_message: Error message
            error_phase: Phase where error occurred
        """
        db = SessionLocal()
        try:
            job = db.query(Job).filter(Job.job_id == job_id).first()
            if job:
                job.status = "failed"
                job.error_message = error_message
                job.error_phase = error_phase
                job.updated_at = datetime.utcnow()
                db.commit()
                logger.error(f"Job {job_id} failed in {error_phase} phase: {error_message}")
        except Exception as e:
            db.rollback()
            logger.error(f"Error saving job error: {str(e)}")
            raise
        finally:
            db.close()
    
    def _save_data(self, job_id: str, field_name: str, data: Dict[str, Any]):
        """Internal method to save data to a specific field."""
        db = SessionLocal()
        try:
            job = db.query(Job).filter(Job.job_id == job_id).first()
            if job:
                setattr(job, field_name, data)
                job.updated_at = datetime.utcnow()
                db.commit()
                logger.info(f"Saved {field_name} for job {job_id}")
        except Exception as e:
            db.rollback()
            logger.error(f"Error saving {field_name}: {str(e)}")
            raise
        finally:
            db.close()
