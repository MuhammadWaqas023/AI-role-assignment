import pytest
from unittest.mock import patch, Mock
from main import ArticleGenerator
from models.article import ArticleRequest, GeneratedArticle
from models.validation import ValidationReport


class TestArticleGeneratorIntegration:
    """Integration tests for the complete article generation pipeline."""
    
    @patch('agents.research_agent.TavilyService')
    @patch('agents.analyzer_agent.OpenAIService')
    @patch('agents.outliner_agent.OpenAIService')
    @patch('agents.writer_agent.OpenAIService')
    def test_full_pipeline(self, mock_writer_ai, mock_outliner_ai, mock_analyzer_ai, mock_tavily):
        """Test complete article generation pipeline."""
        # Mock all API calls
        self._setup_mocks(mock_tavily, mock_analyzer_ai, mock_outliner_ai, mock_writer_ai)
        
        # Create request
        request = ArticleRequest(
            topic="test topic",
            target_word_count=1500,
            language="en"
        )
        
        # Generate article
        generator = ArticleGenerator()
        job_id, article = generator.generate_article(request)
        
        # Verify
        assert job_id is not None
        assert isinstance(article, GeneratedArticle)
        assert article.topic == "test topic"
        assert article.total_word_count > 0
    
    @patch('agents.research_agent.TavilyService')
    def test_research_phase_failure(self, mock_tavily):
        """Test pipeline handles research phase failures."""
        mock_tavily.return_value.search.side_effect = Exception("API Error")
        
        request = ArticleRequest(topic="test topic")
        generator = ArticleGenerator()
        
        with pytest.raises(Exception):
            generator.generate_article(request)
    
    @patch('agents.research_agent.TavilyService')
    @patch('agents.analyzer_agent.OpenAIService')
    @patch('agents.outliner_agent.OpenAIService')
    @patch('agents.writer_agent.OpenAIService')
    def test_job_resume(self, mock_writer_ai, mock_outliner_ai, mock_analyzer_ai, mock_tavily):
        """Test job resume capability."""
        self._setup_mocks(mock_tavily, mock_analyzer_ai, mock_outliner_ai, mock_writer_ai)
        
        # Create and partially complete a job
        request = ArticleRequest(topic="test topic")
        generator = ArticleGenerator()
        
        # This would normally fail mid-way, but for testing we complete it
        job_id, _ = generator.generate_article(request)
        
        # Try to resume (should complete immediately since job is done)
        article = generator.resume_job(job_id)
        assert isinstance(article, GeneratedArticle)
    
    def _setup_mocks(self, mock_tavily, mock_analyzer_ai, mock_outliner_ai, mock_writer_ai):
        """Setup all mocks for testing."""
        from models.serp import SERPResult
        
        # Mock Tavily
        mock_tavily.return_value.search.return_value = [
            SERPResult(rank=i, url=f"https://example.com/{i}", title=f"Title {i}", snippet=f"Snippet {i}")
            for i in range(1, 11)
        ]
        
        # Mock Analyzer AI
        mock_analyzer_ai.return_value.generate_structured_data.return_value = {
            "common_themes": ["theme1", "theme2", "theme3", "theme4", "theme5"],
            "primary_keyword": "test keyword",
            "secondary_keywords": ["kw1", "kw2", "kw3", "kw4", "kw5"],
            "content_patterns": ["pattern1", "pattern2"]
        }
        
        # Mock Outliner AI
        mock_outliner_ai.return_value.generate_structured_data.return_value = {
            "h1_title": "Test Article Title with test keyword",
            "target_audience": "Test audience",
            "content_angle": "Test angle",
            "sections": [
                {
                    "heading": f"Section {i}",
                    "estimated_word_count": 200,
                    "key_points": ["point1", "point2"],
                    "subsections": [
                        {
                            "heading": f"Subsection {i}.{j}",
                            "estimated_word_count": 100,
                            "key_points": ["point1"]
                        }
                        for j in range(1, 3)
                    ]
                }
                for i in range(1, 6)
            ],
            "total_estimated_word_count": 1500
        }
        
        # Mock Writer AI
        mock_writer_ai.return_value.generate_structured_data.side_effect = [
            {  # SEO metadata
                "title_tag": "Test Article Title with test keyword (50-60 chars)",
                "meta_description": "This is a test meta description that is between 150 and 160 characters long and includes the test keyword for SEO purposes and testing validation."
            },
            {  # Internal links
                "links": [
                    {
                        "anchor_text": f"test link {i}",
                        "target_page": f"test page {i}",
                        "context": "test context"
                    }
                    for i in range(1, 4)
                ]
            },
            {  # External references
                "references": [
                    {
                        "anchor_text": f"test ref {i}",
                        "target_url": f"https://example.com/{i}",
                        "context": "test context"
                    }
                    for i in range(1, 3)
                ]
            }
        ]
        
        # Mock text generation (introduction and sections)
        mock_writer_ai.return_value.generate_text.return_value = (
            "test keyword " + "test content " * 30
        )
