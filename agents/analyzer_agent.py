from services.openai_service import OpenAIService
from models.serp import SERPAnalysis
import logging

logger = logging.getLogger(__name__)


class AnalyzerAgent:
    """Agent responsible for analyzing SERP results to extract themes and keywords."""
    
    def __init__(self):
        """Initialize analyzer agent with OpenAI service."""
        self.openai_service = OpenAIService()
    
    def analyze(self, serp_analysis: SERPAnalysis) -> SERPAnalysis:
        """
        Analyze SERP results to identify themes, keywords, and patterns.
        
        Args:
            serp_analysis: SERPAnalysis object with search results
            
        Returns:
            Updated SERPAnalysis with themes, keywords, and patterns
            
        Raises:
            Exception: If analysis fails
        """
        try:
            logger.info(f"Starting analysis of {len(serp_analysis.results)} SERP results")
            
            # Build prompt for analysis
            prompt = self._build_analysis_prompt(serp_analysis)
            
            # Get structured analysis from GPT-4
            system_message = (
                "You are an expert SEO analyst. Analyze search results and extract "
                "common themes, keywords, and content patterns. Return your analysis "
                "as a JSON object."
            )
            
            analysis_data = self.openai_service.generate_structured_data(
                prompt=prompt,
                system_message=system_message,
                temperature=0.3  # Lower temperature for more consistent analysis
            )
            
            # Update SERP analysis with extracted data
            serp_analysis.common_themes = analysis_data.get("common_themes", [])
            serp_analysis.real_entities = analysis_data.get("real_entities", [])
            serp_analysis.authoritative_sources = analysis_data.get("authoritative_sources", [])
            serp_analysis.primary_keyword = analysis_data.get("primary_keyword", "")
            serp_analysis.secondary_keywords = analysis_data.get("secondary_keywords", [])
            serp_analysis.content_patterns = analysis_data.get("content_patterns", [])
            
            logger.info(
                f"Analysis completed: {len(serp_analysis.common_themes)} themes, "
                f"{len(serp_analysis.secondary_keywords)} secondary keywords"
            )
            
            return serp_analysis
            
        except Exception as e:
            logger.error(f"Analysis failed: {str(e)}")
            raise Exception(f"Analysis phase failed: {str(e)}")
    
    def _build_analysis_prompt(self, serp_analysis: SERPAnalysis) -> str:
        """Build prompt for SERP analysis."""
        prompt = f"""Analyze the following top 10 search results for the topic: "{serp_analysis.topic}"
 
Search Results:
"""
        for result in serp_analysis.results:
            prompt += f"\n{result.rank}. {result.title}\n"
            prompt += f"   URL: {result.url}\n"
            prompt += f"   Snippet: {result.snippet}\n"
        
        prompt += """
Based on these results, provide a comprehensive SEO analysis in JSON format with the following structure:
 
{
  "common_themes": ["theme1", "theme2", ...],
  "real_entities": ["Tool Name 1", "Tool Name 2", ...],
  "authoritative_sources": ["domain.com", "another.com", ...],
  "primary_keyword": "main keyword",
  "secondary_keywords": ["keyword1", "keyword2", ...],
  "content_patterns": ["pattern1", "pattern2", ...]
}
 
Focus on:
1. Identifying REAL TOOLS and software products mentioned in multiple results to prevent hallucinations
2. Identifying AUTHORITATIVE SOURCES (high-authority domains) found in research
3. Extracting relevant keywords and successful content patterns
"""
        return prompt
