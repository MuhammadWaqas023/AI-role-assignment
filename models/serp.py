from typing import List
from pydantic import BaseModel, Field


class SERPResult(BaseModel):
    """Individual search engine result."""
    rank: int = Field(..., description="Position in search results (1-10)")
    url: str = Field(..., description="URL of the result")
    title: str = Field(..., description="Title of the page")
    snippet: str = Field(..., description="Snippet/description from search results")


class SERPAnalysis(BaseModel):
    """Complete analysis of search engine results."""
    topic: str = Field(..., description="The search topic")
    results: List[SERPResult] = Field(..., description="Top 10 search results")
    common_themes: List[str] = Field(default_factory=list, description="Common themes across results (5-8)")
    real_entities: List[str] = Field(default_factory=list, description="Specific real-world tools/entities found in results")
    authoritative_sources: List[str] = Field(default_factory=list, description="Highly authoritative domains/sources found in results")
    primary_keyword: str = Field("", description="Primary keyword identified")
    secondary_keywords: List[str] = Field(default_factory=list, description="Secondary keywords (5-10)")
    content_patterns: List[str] = Field(default_factory=list, description="Successful content patterns identified")
