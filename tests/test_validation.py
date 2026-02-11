import pytest
from validation import SEOValidator
from models.article import (
    GeneratedArticle,
    SEOMetadata,
    ArticleSection,
    LinkingSuggestion,
    KeywordAnalysis
)


class TestSEOValidator:
    """Tests for SEO validation."""
    
    def test_valid_article(self):
        """Test validation of a properly formatted article."""
        article = self._create_valid_article()
        
        validator = SEOValidator()
        report = validator.validate(article)
        
        assert report.is_valid
        assert report.quality_score > 70
        assert len(report.failed_checks) == 0
    
    def test_word_count_validation(self):
        """Test word count validation."""
        article = self._create_valid_article()
        article.total_word_count = 500  # Too short
        article.keyword_analysis.total_word_count = 500
        
        validator = SEOValidator()
        report = validator.validate(article)
        
        # Should have a failed word count check
        word_count_checks = [c for c in report.failed_checks if c.check_name == "Word Count"]
        assert len(word_count_checks) > 0
    
    def test_keyword_density_validation(self):
        """Test keyword density validation."""
        article = self._create_valid_article()
        article.keyword_analysis.primary_keyword_density = 5.0  # Too high
        
        validator = SEOValidator()
        report = validator.validate(article)
        
        # Should have a warning about keyword density
        density_checks = [c for c in report.warnings if c.check_name == "Keyword Density"]
        assert len(density_checks) > 0
    
    def test_heading_structure_validation(self):
        """Test heading structure validation."""
        article = self._create_valid_article()
        article.sections = article.sections[:2]  # Too few sections
        
        validator = SEOValidator()
        report = validator.validate(article)
        
        # Should fail heading structure check
        heading_checks = [c for c in report.failed_checks if c.check_name == "Heading Structure"]
        assert len(heading_checks) > 0
    
    def test_keyword_placement_validation(self):
        """Test primary keyword placement validation."""
        article = self._create_valid_article()
        article.introduction = "This introduction does not contain the main phrase."
        
        validator = SEOValidator()
        report = validator.validate(article)
        
        # Should fail keyword placement check
        placement_checks = [c for c in report.failed_checks if c.check_name == "Primary Keyword Placement"]
        assert len(placement_checks) > 0
    
    def _create_valid_article(self) -> GeneratedArticle:
        """Create a valid article for testing."""
        keyword = "test keyword"
        
        # Create sections (5 H2s with 2 H3s each)
        sections = []
        for i in range(1, 6):
            sections.append(ArticleSection(
                heading=f"Section {i}",
                level=2,
                content=f"{keyword} " + "content " * 50,
                word_count=200
            ))
            for j in range(1, 3):
                sections.append(ArticleSection(
                    heading=f"Subsection {i}.{j}",
                    level=3,
                    content="content " * 50,
                    word_count=150
                ))
        
        return GeneratedArticle(
            topic="test topic",
            seo_metadata=SEOMetadata(
                title_tag=f"Test Title with {keyword} (50-60 chars)",
                meta_description=f"Test description with {keyword} that is between 150 and 160 characters long for proper SEO optimization and testing purposes here.",
                primary_keyword=keyword,
                secondary_keywords=["kw1", "kw2", "kw3"]
            ),
            introduction=f"{keyword} appears in the first 100 words. " + "Introduction content " * 30,
            sections=sections,
            internal_links=[
                LinkingSuggestion(
                    anchor_text=f"link {i}",
                    target_page=f"page {i}",
                    context="context",
                    is_internal=True
                )
                for i in range(1, 4)
            ],
            external_references=[
                LinkingSuggestion(
                    anchor_text=f"ref {i}",
                    target_url=f"https://example.com/{i}",
                    context="context",
                    is_internal=False
                )
                for i in range(1, 3)
            ],
            keyword_analysis=KeywordAnalysis(
                primary_keyword=keyword,
                primary_keyword_count=15,
                primary_keyword_density=1.0,
                secondary_keywords=["kw1", "kw2"],
                total_word_count=1500
            ),
            total_word_count=1500
        )
