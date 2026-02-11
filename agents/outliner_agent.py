from services.openai_service import OpenAIService
from models.serp import SERPAnalysis
from models.outline import ArticleOutline, OutlineSection
import logging

logger = logging.getLogger(__name__)


class OutlinerAgent:
    """Agent responsible for generating article outlines based on SERP analysis."""
    
    def __init__(self):
        """Initialize outliner agent with OpenAI service."""
        self.openai_service = OpenAIService()
    
    def create_outline(
        self,
        serp_analysis: SERPAnalysis,
        target_word_count: int = 1500
    ) -> ArticleOutline:
        """
        Create a detailed article outline based on SERP analysis.
        
        Args:
            serp_analysis: SERPAnalysis with themes and keywords
            target_word_count: Target word count for the article
            
        Returns:
            ArticleOutline object with structured sections
            
        Raises:
            Exception: If outline creation fails
        """
        try:
            logger.info(f"Creating outline for topic: {serp_analysis.topic}")
            
            # Build prompt for outline generation
            prompt = self._build_outline_prompt(serp_analysis, target_word_count)
            
            # Get structured outline from GPT-4
            system_message = (
                "You are an expert SEO content strategist. Create detailed article "
                "outlines that are comprehensive, well-structured, and optimized for "
                "search engines. Return your outline as a JSON object."
            )
            
            outline_data = self.openai_service.generate_structured_data(
                prompt=prompt,
                system_message=system_message,
                temperature=0.5
            )
            
            # Parse sections
            sections = []
            for section_data in outline_data.get("sections", []):
                subsections = [
                    OutlineSection(
                        heading=sub.get("heading", ""),
                        level=3,
                        subsections=[],
                        estimated_word_count=sub.get("estimated_word_count", 0),
                        key_points=sub.get("key_points", [])
                    )
                    for sub in section_data.get("subsections", [])
                ]
                
                section = OutlineSection(
                    heading=section_data.get("heading", ""),
                    level=2,
                    subsections=subsections,
                    estimated_word_count=section_data.get("estimated_word_count", 0),
                    key_points=section_data.get("key_points", [])
                )
                sections.append(section)
            
            # Create outline object
            outline = ArticleOutline(
                h1_title=outline_data.get("h1_title", ""),
                primary_keyword=serp_analysis.primary_keyword,
                sections=sections,
                entities_to_feature=outline_data.get("entities_to_feature", serp_analysis.real_entities),
                total_estimated_word_count=outline_data.get("total_estimated_word_count", target_word_count),
                target_audience=outline_data.get("target_audience", ""),
                content_angle=outline_data.get("content_angle", ""),
                keyword_variations=outline_data.get("keyword_variations", [])
            )
            
            logger.info(f"Outline created with {len(sections)} main sections")
            return outline
            
        except Exception as e:
            logger.error(f"Outline creation failed: {str(e)}")
            raise Exception(f"Outline phase failed: {str(e)}")
    
    def _build_outline_prompt(self, serp_analysis: SERPAnalysis, target_word_count: int) -> str:
        """Build prompt for outline generation with dynamic section counts."""
        
        # Calculate appropriate section counts based on length
        if target_word_count <= 1200:
            h2_limit = "3-4"
            h3_limit = "1-2"
        elif target_word_count <= 1600:
            h2_limit = "4-5"
            h3_limit = "2"
        else:
            h2_limit = "6-8"
            h3_limit = "2-3"
            
        prompt = f"""Create a detailed SEO-optimized article outline for the topic: "{serp_analysis.topic}"

Target Word Count: {target_word_count} words
Primary Keyword: {serp_analysis.primary_keyword}
Secondary Keywords: {', '.join(serp_analysis.secondary_keywords)}

Common Themes to Cover:
"""
        for idx, theme in enumerate(serp_analysis.common_themes, 1):
            prompt += f"{idx}. {theme}\n"
        
        prompt += f"""
Content Patterns Identified:
"""
        for pattern in serp_analysis.content_patterns:
            prompt += f"- {pattern}\n"
            
        prompt += f"""
Real Tools/Entities Found in Research (USE ONLY THESE):
{', '.join(serp_analysis.real_entities)}

Authoritative Sources Found:
{', '.join(serp_analysis.authoritative_sources)}

Create a comprehensive article outline in JSON format with the following structure:

{{
  "h1_title": "Main title with primary keyword",
  "target_audience": "Description of target audience",
  "content_angle": "Unique angle or approach for this article",
  "entities_to_feature": ["Tool 1", "Tool 2", ...],
  "keyword_variations": ["Variation 1", "Variation 2", "Synonym 1", ...],
  "sections": [
    {{
      "heading": "H2 section heading",
      "estimated_word_count": 250,
      "key_points": ["point 1 with specific data/stat", "point 2"],
      "subsections": [
        {{
          "heading": "H3 subsection heading",
          "estimated_word_count": 150,
          "key_points": ["point1"]
        }}
      ]
    }}
  ],
  "total_estimated_word_count": {target_word_count}
}}

STRICT Requirements:
1. STRUCTURE: Create {h2_limit} H2 sections. Each H2 should have {h3_limit} H3 subsections. 
2. WORD COUNT MATH: The sum of `estimated_word_count` for all sections AND subsections MUST exactly equal {target_word_count}.
3. NO OVER-PLANNING: For a {target_word_count} word article, do not create more than {h2_limit} major sections. Target a tighter range of 1600-1700 words if the default 1500 is requested.
4. CRITICAL: Use the exact topic "{serp_analysis.topic}" as the h1_title without any rephrasing.
5. FEATURE REAL TOOLS: Use ONLY the real tools/entities identified in research.
6. KEYWORD VARIATIONS: Identify 3-5 synonyms or variations of the primary keyword "{serp_analysis.primary_keyword}" to use throughout the article to avoid stuffing.
7. Distribute word count logically: Intro (approx 15% of total), H2s (remaining 85% split among them).
8. SPECIFICITY: Ensure key_points include requests for specific numbers, stats, or data found in the SERP snippets.
"""
        return prompt
