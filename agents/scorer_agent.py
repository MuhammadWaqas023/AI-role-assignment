from services.openai_service import OpenAIService
from models.article import GeneratedArticle
import logging

logger = logging.getLogger(__name__)


class ScorerAgent:
    """Agent responsible for scoring the quality of generated articles."""
    
    def __init__(self):
        """Initialize scorer agent with OpenAI service."""
        self.openai_service = OpenAIService()
    
    def score_article(self, article: GeneratedArticle) -> dict:
        """
        Evaluate the article quality using LLM across multiple dimensions.
        
        Args:
            article: GeneratedArticle to evaluate
            
        Returns:
            Dictionary with scores and feedback
        """
        try:
            logger.info(f"Scoring article quality for topic: {article.topic}")
            
            # Prepare content for evaluation (truncate if too long, but usually fine for GPT-4 turbo)
            content_preview = f"Title: {article.seo_metadata.title_tag}\n\nIntro: {article.introduction[:500]}...\n\n"
            for section in article.sections[:3]:
                content_preview += f"## {section.heading}\n{section.content[:300]}...\n\n"
            
            prompt = f"""Evaluate the quality of the following SEO article:

{content_preview}

Original Topic: {article.topic}
Primary Keyword: {article.seo_metadata.primary_keyword}

Provide a detailed quality score in JSON format with the following structure:
{{
  "overall_score": 85,  // 0-100 score
  "readability": {{
    "score": 90,
    "feedback": "Clear, concise language used throughout."
  }},
  "seo_optimization": {{
    "score": 80,
    "feedback": "Keyword placement is natural, but could be denser in H2s."
  }},
  "factual_grounding": {{
    "score": 95,
    "feedback": "Uses real-world tools and sources effectively."
  }},
  "engagement": {{
    "score": 85,
    "feedback": "Introduction is strong and hooks the reader."
  }},
  "improvement_suggestions": ["suggestion 1", "suggestion 2"]
}}

Evaluation Criteria:
1. Readability: Tone consistency, sentence structure, accessibility.
2. SEO: Keyword integration, meta consistency, heading structure.
3. Factual Grounding: Accurate use of tools/entities mentioned in topic.
4. Engagement: Hook strength, value proposition, call to action.
"""

            system_message = "You are an expert content editor and SEO specialist. Be critical but fair in your evaluation."
            
            scoring_results = self.openai_service.generate_structured_data(
                prompt=prompt,
                system_message=system_message,
                temperature=0.3
            )
            
            logger.info(f"Article scored: {scoring_results.get('overall_score')}/100")
            return scoring_results
            
        except Exception as e:
            logger.error(f"Scoring failed: {str(e)}")
            # Fallback score if LLM fails
            return {
                "overall_score": 0,
                "error": str(e)
            }
