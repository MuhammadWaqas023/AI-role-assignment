from services.tavily_service import TavilyService
from models.serp import SERPAnalysis, SERPResult
from typing import List
import logging

logger = logging.getLogger(__name__)


class ResearchAgent:
    """Agent responsible for researching top-ranking content using Tavily."""
    
    def __init__(self):
        """Initialize research agent with Tavily service."""
        self.tavily_service = TavilyService()
    
    def research(self, topic: str) -> SERPAnalysis:
        """
        Research top-ranking content for a given topic.
        
        Args:
            topic: The topic to research
            
        Returns:
            SERPAnalysis object with top 10 search results
            
        Raises:
            Exception: If research fails
        """
        try:
            logger.info(f"Starting research for topic: {topic}")
            
            # Fetch top 10 search results
            results = self.tavily_service.search(topic, max_results=10)
            
            # Create SERP analysis object
            analysis = SERPAnalysis(
                topic=topic,
                results=results
            )
            
            logger.info(f"Research completed: found {len(results)} results")
            return analysis
            
        except Exception as e:
            logger.error(f"Research failed for topic '{topic}': {str(e)}")
            raise Exception(f"Research phase failed: {str(e)}")
