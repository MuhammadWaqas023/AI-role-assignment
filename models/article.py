from typing import List, Optional
from pydantic import BaseModel, Field


class ArticleRequest(BaseModel):
    """User request for article generation."""
    topic: str = Field(..., description="The topic to write about")
    target_word_count: int = Field(1500, ge=1200, le=2000, description="Target word count for the article")
    language: str = Field("en", description="Language code (e.g., 'en', 'es', 'fr')")


class SEOMetadata(BaseModel):
    """SEO metadata for the article."""
    title_tag: str = Field(..., description="Title tag (50-60 characters)")
    meta_description: str = Field(..., description="Meta description (150-160 characters)")
    primary_keyword: str = Field(..., description="Primary keyword for the article")
    secondary_keywords: List[str] = Field(..., description="List of secondary keywords")


class ArticleSection(BaseModel):
    """Individual section of the article."""
    heading: str = Field(..., description="Section heading (H2 or H3)")
    level: int = Field(..., ge=1, le=3, description="Heading level (1=H1, 2=H2, 3=H3)")
    content: str = Field(..., description="Section content")
    word_count: int = Field(..., description="Word count of this section")


class LinkingSuggestion(BaseModel):
    """Internal or external linking suggestion."""
    anchor_text: str = Field(..., description="Suggested anchor text")
    target_url: Optional[str] = Field(None, description="Target URL (if external)")
    target_page: Optional[str] = Field(None, description="Target page description (if internal)")
    context: str = Field(..., description="Where/why to place this link")
    is_internal: bool = Field(..., description="True for internal links, False for external")


class KeywordAnalysis(BaseModel):
    """Keyword usage analysis."""
    primary_keyword: str
    primary_keyword_count: int
    primary_keyword_density: float
    secondary_keywords: List[str]
    total_word_count: int


class GeneratedArticle(BaseModel):
    """Complete generated article with all components."""
    topic: str
    seo_metadata: SEOMetadata
    introduction: str = Field(..., description="Article introduction (200-250 words)")
    sections: List[ArticleSection] = Field(..., description="All article sections")
    internal_links: List[LinkingSuggestion] = Field(..., description="Internal linking suggestions")
    external_references: List[LinkingSuggestion] = Field(..., description="External reference suggestions")
    keyword_analysis: KeywordAnalysis
    total_word_count: int
    quality_score: Optional[float] = None
    quality_report: Optional[dict] = None
    
    def to_markdown(self) -> str:
        """Convert article to markdown format."""
        md = f"# {self.seo_metadata.title_tag}\n\n"
        md += f"**Meta Description:** {self.seo_metadata.meta_description}\n\n"
        md += f"---\n\n"
        md += f"{self.introduction}\n\n"
        
        for section in self.sections:
            heading_prefix = "#" * section.level
            md += f"{heading_prefix} {section.heading}\n\n"
            md += f"{section.content}\n\n"
        
        md += f"\n---\n\n"
        md += f"## SEO and Linking Analysis\n\n"
        
        md += f"### Keyword Analysis\n"
        md += f"- **Primary Keyword:** {self.keyword_analysis.primary_keyword}\n"
        md += f"- **Occurrences:** {self.keyword_analysis.primary_keyword_count}\n"
        md += f"- **Density:** {self.keyword_analysis.primary_keyword_density:.2f}%\n"
        md += f"- **Secondary Keywords Used:** {', '.join(self.seo_metadata.secondary_keywords)}\n"
        md += f"- **Total Word Count:** {self.total_word_count}\n\n"
        
        if self.internal_links:
            md += f"### Internal Linking Suggestions\n"
            for link in self.internal_links:
                md += f"- **Anchor:** {link.anchor_text}\n"
                md += f"  - **Target:** {link.target_page}\n"
                md += f"  - **Context:** {link.context}\n"
            md += "\n"
            
        if self.external_references:
            md += f"### External References\n"
            for ref in self.external_references:
                md += f"- **Source:** {ref.anchor_text}\n"
                md += f"  - **URL/Type:** {ref.target_url}\n"
                md += f"  - **Placement:** {ref.context}\n"
            md += "\n"
            
        if self.quality_report:
            md += f"---\n\n"
            md += f"## AI Quality Assessment\n\n"
            qr = self.quality_report
            md += f"- **Overall Quality Score:** {self.quality_score}/100\n"
            md += f"- **Readability:** {qr.get('readability', {}).get('score')}/100 - {qr.get('readability', {}).get('feedback')}\n"
            md += f"- **SEO Optimization:** {qr.get('seo_optimization', {}).get('score')}/100 - {qr.get('seo_optimization', {}).get('feedback')}\n"
            md += f"- **Factual Grounding:** {qr.get('factual_grounding', {}).get('score')}/100 - {qr.get('factual_grounding', {}).get('feedback')}\n"
            md += f"- **Engagement:** {qr.get('engagement', {}).get('score')}/100 - {qr.get('engagement', {}).get('feedback')}\n\n"
            
        return md
