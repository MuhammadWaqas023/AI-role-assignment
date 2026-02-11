"""
SEO Article Generator System

An intelligent backend service that automatically generates SEO-optimized articles
by analyzing top-ranking search results and creating similar high-quality content.
"""

from agents import ResearchAgent, AnalyzerAgent, OutlinerAgent, WriterAgent
from validation import SEOValidator
from services import JobService
from models import ArticleRequest, GeneratedArticle
from database import init_db
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ArticleGenerator:
    """Main orchestrator for article generation pipeline."""
    
    def __init__(self):
        """Initialize article generator with all agents and services."""
        self.research_agent = ResearchAgent()
        self.analyzer_agent = AnalyzerAgent()
        self.outliner_agent = OutlinerAgent()
        self.writer_agent = WriterAgent()
        self.validator = SEOValidator()
        self.job_service = JobService()
        
        # Initialize database
        init_db()
        logger.info("ArticleGenerator initialized")
    
    def generate_article(self, request: ArticleRequest) -> tuple[str, GeneratedArticle]:
        """
        Generate a complete SEO-optimized article.
        
        Args:
            request: ArticleRequest with topic and parameters
            
        Returns:
            Tuple of (job_id, GeneratedArticle)
            
        Raises:
            Exception: If any phase fails
        """
        job_id = None
        
        try:
            # Create job
            logger.info(f"Starting article generation for: {request.topic}")
            job_id = self.job_service.create_job(
                topic=request.topic,
                target_word_count=request.target_word_count,
                language=request.language
            )
            
            # Update status to running
            self.job_service.update_status(job_id, "running")
            
            # Phase 1: Research
            logger.info(f"[{job_id}] Phase 1: Research")
            serp_analysis = self._execute_research_phase(job_id, request.topic)
            
            # Phase 2: Analysis
            logger.info(f"[{job_id}] Phase 2: Analysis")
            serp_analysis = self._execute_analysis_phase(job_id, serp_analysis)
            
            # Phase 3: Outline
            logger.info(f"[{job_id}] Phase 3: Outline")
            outline = self._execute_outline_phase(job_id, serp_analysis, request.target_word_count)
            
            # Phase 4: Writing
            logger.info(f"[{job_id}] Phase 4: Writing")
            article = self._execute_writing_phase(job_id, outline, request.topic, serp_analysis)
            
            # Phase 5: Validation
            logger.info(f"[{job_id}] Phase 5: Validation")
            validation_report = self._execute_validation_phase(job_id, article)
            
            # Attach quality results to the article object
            article.quality_score = validation_report.quality_score
            article.quality_report = validation_report.quality_report
            
            # Save final article
            self.job_service.save_article_data(job_id, article.model_dump())
            
            # Mark as completed
            self.job_service.update_status(job_id, "completed")
            
            logger.info(f"[{job_id}] Article generation completed successfully")
            logger.info(f"[{job_id}] Quality Score: {validation_report.quality_score}/100")
            
            return job_id, article
            
        except Exception as e:
            logger.error(f"Article generation failed: {str(e)}")
            if job_id:
                # Determine which phase failed based on error message
                phase = "unknown"
                if "Research" in str(e):
                    phase = "research"
                elif "Analysis" in str(e):
                    phase = "analysis"
                elif "Outline" in str(e):
                    phase = "outline"
                elif "Writing" in str(e):
                    phase = "writing"
                elif "Validation" in str(e):
                    phase = "validation"
                
                self.job_service.save_error(job_id, str(e), phase)
            raise
    
    def resume_job(self, job_id: str) -> GeneratedArticle:
        """
        Resume a failed or interrupted job.
        
        Args:
            job_id: Job ID to resume
            
        Returns:
            GeneratedArticle
            
        Raises:
            Exception: If job not found or resume fails
        """
        logger.info(f"Attempting to resume job: {job_id}")
        
        job = self.job_service.get_job(job_id)
        if not job:
            raise Exception(f"Job {job_id} not found")
        
        # Check what data we already have and resume from next phase
        if job.article_data:
            logger.info(f"[{job_id}] Article already completed")
            return GeneratedArticle(**job.article_data)
        
        # Update status to running
        self.job_service.update_status(job_id, "running")
        
        try:
            # Resume from appropriate phase
            if not job.serp_data:
                logger.info(f"[{job_id}] Resuming from Research phase")
                serp_analysis = self._execute_research_phase(job_id, job.topic)
            else:
                from models.serp import SERPAnalysis
                serp_analysis = SERPAnalysis(**job.serp_data)
            
            if not job.serp_data or not serp_analysis.common_themes:
                logger.info(f"[{job_id}] Resuming from Analysis phase")
                serp_analysis = self._execute_analysis_phase(job_id, serp_analysis)
            
            if not job.outline_data:
                logger.info(f"[{job_id}] Resuming from Outline phase")
                outline = self._execute_outline_phase(job_id, serp_analysis, job.target_word_count)
            else:
                from models.outline import ArticleOutline
                outline = ArticleOutline(**job.outline_data)
            
            logger.info(f"[{job_id}] Resuming from Writing phase")
            article = self._execute_writing_phase(job_id, outline, job.topic, serp_analysis)
            
            logger.info(f"[{job_id}] Executing Validation phase")
            validation_report = self._execute_validation_phase(job_id, article)
            
            # Attach quality results to the resumed article
            article.quality_score = validation_report.quality_score
            article.quality_report = validation_report.quality_report
            
            # Save and complete
            self.job_service.save_article_data(job_id, article.model_dump())
            self.job_service.update_status(job_id, "completed")
            
            logger.info(f"[{job_id}] Job resumed and completed successfully")
            return article
            
        except Exception as e:
            logger.error(f"Job resume failed: {str(e)}")
            self.job_service.save_error(job_id, str(e), "resume")
            raise
    
    def _execute_research_phase(self, job_id: str, topic: str):
        """Execute research phase."""
        try:
            serp_analysis = self.research_agent.research(topic)
            self.job_service.save_serp_data(job_id, serp_analysis.model_dump())
            return serp_analysis
        except Exception as e:
            raise Exception(f"Research phase failed: {str(e)}")
    
    def _execute_analysis_phase(self, job_id: str, serp_analysis):
        """Execute analysis phase."""
        try:
            serp_analysis = self.analyzer_agent.analyze(serp_analysis)
            self.job_service.save_serp_data(job_id, serp_analysis.model_dump())
            return serp_analysis
        except Exception as e:
            raise Exception(f"Analysis phase failed: {str(e)}")
    
    def _execute_outline_phase(self, job_id: str, serp_analysis, target_word_count: int):
        """Execute outline phase."""
        try:
            outline = self.outliner_agent.create_outline(serp_analysis, target_word_count)
            self.job_service.save_outline_data(job_id, outline.model_dump())
            return outline
        except Exception as e:
            raise Exception(f"Outline phase failed: {str(e)}")
    
    def _execute_writing_phase(self, job_id: str, outline, topic: str, serp_analysis):
        """Execute writing phase."""
        try:
            article = self.writer_agent.write_article(outline, topic, serp_analysis)
            return article
        except Exception as e:
            raise Exception(f"Writing phase failed: {str(e)}")
    
    def _execute_validation_phase(self, job_id: str, article):
        """Execute validation phase."""
        try:
            validation_report = self.validator.validate(article)
            self.job_service.save_validation_data(job_id, validation_report.model_dump())
            return validation_report
        except Exception as e:
            raise Exception(f"Validation phase failed: {str(e)}")


def main():
    """Interactive article generator - prompts user for input."""
    print("\n" + "="*80)
    print("SEO Article Generator")
    print("="*80 + "\n")
    
    # Get topic from user
    topic = input("Enter the article topic: ").strip()
    
    # Validate topic
    if not topic:
        print(" Error: Topic cannot be empty!")
        return
    
    # Get word count (optional)
    word_count_input = input("Target word count (press Enter for default 1500): ").strip()
    target_word_count = int(word_count_input) if word_count_input else 1500
    
    # Get language (optional)
    language = input("Language code (press Enter for default 'en'): ").strip() or "en"
    
    print(f"\nGenerating article about: '{topic}'")
    print(f"Target word count: {target_word_count}")
    print(f"Language: {language}")
    print("\nThis will take 2-4 minutes...\n")
    
    # Create article request
    request = ArticleRequest(
        topic=topic,
        target_word_count=target_word_count,
        language=language
    )
    
    # Generate article
    generator = ArticleGenerator()
    job_id, article = generator.generate_article(request)
    
    # Save to file
    # Sanitize topic for filename
    safe_topic = "".join([c if c.isalnum() or c in (" ", "-", "_") else "" for c in topic]).strip()
    output_file = f"{safe_topic}.md" if safe_topic else f"article_{job_id}.md"
    
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(article.to_markdown())
    
    print(f"\n{'='*80}")
    print(f"Article saved to: {output_file}")
    print(f"{'='*80}\n")
    
    # Print article to terminal (as backup/preview)
    # print(article.to_markdown()) # Commented out to avoid encoding issues or add custom print if needed
    
    print(f"\n{'='*80}")
    print(f"Generation Complete!")
    print(f"{'='*80}\n")


if __name__ == "__main__":
    main()
