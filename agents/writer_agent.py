from services.openai_service import OpenAIService
from models.serp import SERPAnalysis, SERPResult
from models.outline import ArticleOutline, OutlineSection
from models.article import (
    GeneratedArticle,
    SEOMetadata,
    ArticleSection,
    LinkingSuggestion,
    KeywordAnalysis
)
import logging
import re
import random

logger = logging.getLogger(__name__)


class WriterAgent:
    """Agent responsible for writing the complete article based on outline."""
    
    def __init__(self):
        """Initialize writer agent with OpenAI service."""
        self.openai_service = OpenAIService()
    
    def write_article(
        self,
        outline: ArticleOutline,
        topic: str,
        serp_analysis: SERPAnalysis
    ) -> GeneratedArticle:
        """
        Write a complete SEO-optimized article based on the outline.
        
        Args:
            outline: ArticleOutline with structure and sections
            topic: Original topic
            serp_analysis: SERPAnalysis for grounding links and data
            
        Returns:
            GeneratedArticle with all content and metadata
            
        Raises:
            Exception: If article writing fails
        """
        try:
            logger.info(f"Starting article writing for: {topic}")
            
            # Detect if this is a listicle format
            is_listicle = self._is_listicle_topic(topic)
            
            # Step 1: Generate linking suggestions FIRST so they can be embedded
            # Ground links in REAL data from SERP
            internal_links = self._generate_internal_links(outline, topic)
            external_references = self._generate_external_references(outline, topic, serp_analysis)
            
            # Step 2: Generate SEO metadata (preserve exact title)
            seo_metadata = self._generate_seo_metadata(outline, topic)
            
            # Step 3: Write introduction (embed links if possible)
            introduction = self._write_introduction(outline, topic, internal_links, external_references, serp_analysis)
            
            # Step 4: Write all sections (embed links and real entities)
            sections = self._write_sections(outline, topic, is_listicle, internal_links, external_references, serp_analysis)
            
            # Step 5: Generate FAQ section
            faq_sections = self._generate_faq_section(topic, outline)
            sections.extend(faq_sections)
            
            # Step 6: Calculate keyword analysis
            all_content = introduction + " " + " ".join([s.content for s in sections])
            keyword_analysis = self._calculate_keyword_analysis(
                all_content,
                outline.primary_keyword
            )
            
            # Step 7: Assemble complete article
            article = GeneratedArticle(
                topic=topic,
                seo_metadata=seo_metadata,
                introduction=introduction,
                sections=sections,
                internal_links=internal_links,
                external_references=external_references,
                keyword_analysis=keyword_analysis,
                total_word_count=keyword_analysis.total_word_count
            )
            
            logger.info(f"Article completed: {article.total_word_count} words")
            return article
            
        except Exception as e:
            logger.error(f"Article writing failed: {str(e)}")
            raise Exception(f"Writing phase failed: {str(e)}")
    
    def _is_listicle_topic(self, topic: str) -> bool:
        """Detect if topic is a listicle (numbered list format)."""
        listicle_patterns = [r'\d+\s+(best|top|ways|tips|tools|reasons|examples|ideas)',
                            r'(best|top)\s+\d+',
                            r'\d+\s+\w+\s+for']
        topic_lower = topic.lower()
        return any(re.search(pattern, topic_lower) for pattern in listicle_patterns)
    
    def _generate_seo_metadata(self, outline: ArticleOutline, topic: str) -> SEOMetadata:
        """Generate SEO metadata (title tag and meta description)."""
        logger.info("Generating SEO metadata")
        
        prompt = f"""Create SEO metadata for an article with the following details:

Original Topic: {topic}
H1 Title: {outline.h1_title}
Primary Keyword: {outline.primary_keyword}
Content Angle: {outline.content_angle}

Generate in JSON format:
{{
  "title_tag": "50-60 character title tag",
  "meta_description": "150-160 character meta description that entices clicks"
}}

CRITICAL Requirements:
- Use the exact topic "{topic}" as the title_tag without any rephrasing or word reordering.
- Title tag should be approximately 50-60 characters if possible, but the priority is PRESERVING the topic exactly.
- Meta description must be 150-160 characters and include the primary keyword.
- Meta description should have a call-to-action.
"""
        
        data = self.openai_service.generate_structured_data(prompt, temperature=0.6)
        
        return SEOMetadata(
            title_tag=data.get("title_tag", "")[:100],  # Allow longer to accommodate exact topic
            meta_description=data.get("meta_description", "")[:160],
            primary_keyword=outline.primary_keyword,
            secondary_keywords=outline.primary_keyword.split() # Or use outline's secondary keywords if available
        )
    
    def _write_introduction(self, outline: ArticleOutline, topic: str, internal_links: list[LinkingSuggestion], external_references: list[LinkingSuggestion], serp_analysis: SERPAnalysis) -> str:
        """Write article introduction with dynamic length and keyword variations."""
        logger.info("Writing introduction")
        
        # Calculate dynamic range (approx 10-15% of total)
        total = outline.total_estimated_word_count
        min_intro = max(100, int(total * 0.10))
        max_intro = max(150, int(total * 0.15))
        
        links_context = "\nLinking Opportunities to consider embedding in markdown format [anchor](url/page):\n"
        for link in internal_links + external_references:
            target = link.target_url if link.target_url else link.target_page
            links_context += f"- Link to: {target} using anchor: '{link.anchor_text}' (Context: {link.context})\n"

        # Provide snippets for grounding
        snippets = "\n".join([f"- {r.snippet}" for r in serp_analysis.results[:3]])

        prompt = f"""Write an engaging introduction for an article about: {topic}

H1 Title: {outline.h1_title}
Primary Keyword: {outline.primary_keyword}
Keyword Variations/Synonyms: {', '.join(outline.keyword_variations)}
Target Audience: {outline.target_audience}
Content Angle: {outline.content_angle}

REAL TOOLS TO FEATURE: {', '.join(outline.entities_to_feature)}

RELEVANT DATA/SNIPPETS FROM RESEARCH:
{snippets}

{links_context}

Requirements:
- {min_intro}-{max_intro} words (STRICT)
- Include the primary keyword or one of its variations in the first 50 words.
- EMBED at least one relevant link from the list above NATURALLY within a sentence (e.g., "According to [anchor](url), ...").
- CRITICAL: NO HALLUCINATIONS. Only mention tools listed in REAL TOOLS ABOVE.
- SPECIFICITY: Use real numbers, percentages, or stats found in the research snippets above.
- Use natural, engaging language. Avoid generic AI phrases like "comprehensive curriculum" or "bridging the gap".
- No headings in the introduction.
"""
        introduction = self.openai_service.generate_text(prompt, temperature=0.7)
        return introduction.strip()
    
    def _write_sections(self, outline: ArticleOutline, topic: str, is_listicle: bool, internal_links: list[LinkingSuggestion], external_references: list[LinkingSuggestion], serp_analysis: SERPAnalysis) -> list[ArticleSection]:
        """Write all article sections based on outline."""
        logger.info(f"Writing {len(outline.sections)} main sections")
        
        sections = []
        for idx, outline_section in enumerate(outline.sections, 1):
            h2_content = self._write_section_content(
                outline_section, 
                outline.primary_keyword,
                outline.keyword_variations,
                outline.entities_to_feature,
                internal_links,
                external_references,
                serp_analysis,
                is_listicle=is_listicle,
                item_number=idx if is_listicle else None
            )
            
            heading = outline_section.heading
            if is_listicle and not heading.strip()[0].isdigit():
                heading = f"{idx}. {heading}"
            
            sections.append(ArticleSection(heading=heading, level=2, content=h2_content, word_count=len(h2_content.split())))
            
            for subsection in outline_section.subsections:
                h3_content = self._write_section_content(
                    subsection, 
                    outline.primary_keyword,
                    outline.keyword_variations,
                    outline.entities_to_feature,
                    internal_links,
                    external_references,
                    serp_analysis,
                    is_listicle=False
                )
                sections.append(ArticleSection(heading=subsection.heading, level=3, content=h3_content, word_count=len(h3_content.split())))
        
        return sections

    def _write_section_content(self, section: OutlineSection, primary_keyword: str, keyword_variations: list[str], entities: list[str], internal_links: list[LinkingSuggestion], external_references: list[LinkingSuggestion], serp_analysis: SERPAnalysis, is_listicle: bool = False, item_number: int = None) -> str:
        """Write content for a single section with embedded links and grounded data."""
        links_context = "\nLinking Opportunities for this section:\n"
        for link in internal_links + external_references:
            if section.heading.lower() in link.context.lower() or any(p.lower() in link.context.lower() for p in section.key_points):
                target = link.target_url if link.target_url else link.target_page
                links_context += f"- Link to: {target} using anchor: '{link.anchor_text}'\n"

        # Provide relevant snippets based on keywords in heading/points
        relevant_snippets = []
        heading_words = set(section.heading.lower().split())
        for result in serp_analysis.results:
            snippet_words = set(result.snippet.lower().split())
            if heading_words.intersection(snippet_words):
                relevant_snippets.append(result.snippet)
        
        # fallback if no overlap
        if not relevant_snippets:
            relevant_snippets = [r.snippet for r in serp_analysis.results[:2]]

        snippets_text = "\n".join([f"- {s}" for s in relevant_snippets[:3]])

        prompt = f"""Write content for the section: "{section.heading}"

Target Word Count: {section.estimated_word_count} words (STRICT LIMIT)
Primary Keyword: {primary_keyword}
Keyword Variations/Synonyms to use: {', '.join(keyword_variations)}
REAL TOOLS TO USE: {', '.join(entities)}

RELEVANT RESEARCH DATA:
{snippets_text}

{links_context}

Key Points:
"""
        for point in section.key_points:
            prompt += f"- {point}\n"
        
        if is_listicle and item_number:
            prompt += f"\nThis is item #{item_number}. Use a numbered format if appropriate.\n"

        prompt += f"""
Requirements:
- WORD COUNT: Strictly stay within {section.estimated_word_count} words. This is a HARD limit.
- NO KEYWORD STUFFING: Mix the primary keyword with the variations/synonyms provided.
- EMBED LINKS NATURALLY: Do not just list them. Integrate them into the flow of your sentences (e.g. "As noted in [anchor](target), ...").
- ONLY use real tools listed in REAL TOOLS. Never invent tool names.
- SPECIFICITY: Include real stats, numbers, or facts found in the RESEARCH DATA above. Avoid generic fluff.
- Avoid repetitive AI descriptions. Be concise and authoritative.
- No heading in response.
"""
        return self.openai_service.generate_text(prompt, temperature=0.7).strip()
    
    def _generate_internal_links(self, outline: ArticleOutline, topic: str) -> list[LinkingSuggestion]:
        """Generate internal linking suggestions with clean internal paths."""
        logger.info("Generating internal linking suggestions")
        
        prompt = f"""Generate 3-5 internal linking suggestions for an article about: {topic}
 
Article sections:
"""
        for section in outline.sections:
            prompt += f"- {section.heading}\n"
        
        prompt += """
Generate in JSON format:
{
  "links": [
    {
      "anchor_text": "suggested anchor text",
      "target_page": "/internal-slug-related-topic",
      "context": "where and why to place this link"
    }
  ]
}
 
Requirements:
- Create 3-5 relevant internal linking opportunities.
- USE CLEAN SLUGS for target_page starting with forward slash (e.g. /best-coding-languages). 
- NEVER use example.com or placeholder URLs.
"""
        
        data = self.openai_service.generate_structured_data(prompt, temperature=0.6)
        
        return [
            LinkingSuggestion(
                anchor_text=link.get("anchor_text", ""),
                target_page=link.get("target_page", ""),
                context=link.get("context", ""),
                is_internal=True
            )
            for link in data.get("links", [])
        ]
    
    def _generate_external_references(self, outline: ArticleOutline, topic: str, serp_analysis: SERPAnalysis) -> list[LinkingSuggestion]:
        """Generate external reference suggestions using REAL SERP URLs."""
        logger.info("Generating external reference suggestions")
        
        # Build a list of real resources from SERP
        real_resources = "\n".join([f"- {r.title}: {r.url}" for r in serp_analysis.results if "example.com" not in r.url])
        
        prompt = f"""Generate 2-4 external reference suggestions for an article about: {topic}

REAL AUTHORITATIVE SOURCES FOUND IN RESEARCH (USE ONLY THESE):
{real_resources}

Article sections:
"""
        for section in outline.sections:
            prompt += f"- {section.heading}\n"

        prompt += """
Generate in JSON format:
{
  "references": [
    {
      "anchor_text": "text describing the source",
      "target_url": "EXACT URL from the list above",
      "context": "which section and why to cite this source"
    }
  ]
}

CRITICAL: Never hallucinate a URL. Only use URLs provided in the REAL AUTHORITATIVE SOURCES list.
"""
        
        data = self.openai_service.generate_structured_data(prompt, temperature=0.6)
        
        return [
            LinkingSuggestion(
                anchor_text=ref.get("anchor_text", ""),
                target_url=ref.get("target_url", ""),
                context=ref.get("context", ""),
                is_internal=False
            )
            for ref in data.get("references", [])
        ]
    
    def _generate_faq_section(self, topic: str, outline: ArticleOutline) -> list[ArticleSection]:
        """Generate FAQ section for SEO (targets 'People Also Ask')."""
        logger.info("Generating FAQ section")
        
        prompt = f"""Generate 5-7 frequently asked questions and answers for an article about: {topic}
 
Primary Keyword: {outline.primary_keyword}
Keyword Variations: {', '.join(outline.keyword_variations)}

Article covers these main topics:
"""
        for section in outline.sections[:5]:
            prompt += f"- {section.heading}\n"
        
        prompt += """
 
Generate in JSON format:
{
  "faqs": [
    {
      "question": "Clear, specific question users would ask",
      "answer": "Concise 2-3 sentence answer"
    }
  ]
}
 
Requirements:
- 5-7 questions that target "People Also Ask" in Google
- Questions should be natural, conversational
- Answers should be informative but concise (50-80 words each)
- Cover different aspects of the topic
- Mix the primary keyword and its variations NATURALLY in the answers.
- UNIQUE: Do not repeat information already covered extensively in the main sections.
"""
        
        try:
            data = self.openai_service.generate_structured_data(prompt, temperature=0.6)
            faqs = data.get("faqs", [])
            
            if not faqs:
                return []
            
            # Create FAQ section
            faq_sections = []
            
            # Add FAQ heading
            faq_intro = "Here are answers to the most commonly asked questions about this topic:"
            faq_sections.append(ArticleSection(
                heading="Frequently Asked Questions (FAQ)",
                level=2,
                content=faq_intro,
                word_count=len(faq_intro.split())
            ))
            
            # Add each Q&A as H3
            for faq in faqs:
                question = faq.get("question", "")
                answer = faq.get("answer", "")
                
                if question and answer:
                    faq_sections.append(ArticleSection(
                        heading=question,
                        level=3,
                        content=answer,
                        word_count=len(answer.split())
                    ))
            
            logger.info(f"Generated {len(faqs)} FAQ items")
            return faq_sections
            
        except Exception as e:
            logger.warning(f"FAQ generation failed: {str(e)}")
            return []  # FAQ is optional, don't fail the whole article
    
    def _calculate_keyword_analysis(self, content: str, primary_keyword: str) -> KeywordAnalysis:
        """Calculate keyword usage metrics."""
        # Count words
        words = content.split()
        total_word_count = len(words)
        
        # Count primary keyword occurrences (case-insensitive)
        content_lower = content.lower()
        keyword_lower = primary_keyword.lower()
        primary_keyword_count = content_lower.count(keyword_lower)
        
        # Calculate density
        primary_keyword_density = (primary_keyword_count / total_word_count * 100) if total_word_count > 0 else 0
        
        return KeywordAnalysis(
            primary_keyword=primary_keyword,
            primary_keyword_count=primary_keyword_count,
            primary_keyword_density=round(primary_keyword_density, 2),
            secondary_keywords=[],  # Could be enhanced to extract these
            total_word_count=total_word_count
        )
