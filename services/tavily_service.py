from typing import List
from tavily import TavilyClient
from config import settings
from models.serp import SERPResult
import logging

logger = logging.getLogger(__name__)


class TavilyService:
    """Service for interacting with Tavily Search API."""
    
    def __init__(self):
        """Initialize Tavily client."""
        self.client = TavilyClient(api_key=settings.tavily_api_key)
    
    def search(self, query: str, max_results: int = 10) -> List[SERPResult]:
        """
        Fetch top search results for a given query.
        
        Args:
            query: Search query/topic
            max_results: Maximum number of results to fetch (default: 10)
            
        Returns:
            List of SERPResult objects
            
        Raises:
            Exception: If API call fails
        """
        try:
            logger.info(f"Searching Tavily for: {query}")
            
            # Perform search using Tavily API
            response = self.client.search(
                query=query,
                search_depth="advanced",
                max_results=max_results
            )
            
            # Parse results into SERPResult objects
            results = []
            for idx, result in enumerate(response.get("results", []), start=1):
                serp_result = SERPResult(
                    rank=idx,
                    url=result.get("url", ""),
                    title=result.get("title", ""),
                    snippet=result.get("content", "")[:500]  # Limit snippet length
                )
                results.append(serp_result)
            
            logger.info(f"Found {len(results)} results for query: {query}")
            return results
            
        except Exception as e:
            logger.error(f"Error searching Tavily: {str(e)}")
            raise Exception(f"Failed to fetch search results: {str(e)}")
