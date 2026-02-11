from .article import (
    ArticleRequest,
    SEOMetadata,
    ArticleSection,
    LinkingSuggestion,
    KeywordAnalysis,
    GeneratedArticle
)
from .serp import SERPResult, SERPAnalysis
from .outline import OutlineSection, ArticleOutline
from .validation import ValidationCheck, ValidationReport

__all__ = [
    "ArticleRequest",
    "SEOMetadata",
    "ArticleSection",
    "LinkingSuggestion",
    "KeywordAnalysis",
    "GeneratedArticle",
    "SERPResult",
    "SERPAnalysis",
    "OutlineSection",
    "ArticleOutline",
    "ValidationCheck",
    "ValidationReport",
]
