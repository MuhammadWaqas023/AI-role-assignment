from typing import List, Optional
from pydantic import BaseModel, Field


class OutlineSection(BaseModel):
    """Section in the article outline."""
    heading: str = Field(..., description="Section heading")
    level: int = Field(..., ge=1, le=3, description="Heading level (1=H1, 2=H2, 3=H3)")
    subsections: List["OutlineSection"] = Field(default_factory=list, description="Subsections under this heading")
    estimated_word_count: int = Field(..., description="Estimated word count for this section")
    key_points: List[str] = Field(default_factory=list, description="Key points to cover in this section")


class ArticleOutline(BaseModel):
    """Complete article outline structure."""
    h1_title: str = Field(..., description="Main H1 title with primary keyword")
    primary_keyword: str = Field(..., description="Primary keyword to target")
    sections: List[OutlineSection] = Field(..., description="H2 sections (5-8)")
    entities_to_feature: List[str] = Field(default_factory=list, description="Specific real tools/entities to include")
    total_estimated_word_count: int = Field(..., description="Total estimated word count")
    target_audience: str = Field("", description="Target audience for the article")
    content_angle: str = Field("", description="Unique angle or approach for the content")
    keyword_variations: List[str] = Field(default_factory=list, description="Synonyms and variations of the primary keyword to avoid stuffing")
