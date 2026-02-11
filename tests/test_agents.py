import pytest
from unittest.mock import Mock, patch
from agents import ResearchAgent, AnalyzerAgent, OutlinerAgent, WriterAgent
from models.serp import SERPAnalysis, SERPResult
from models.outline import ArticleOutline, OutlineSection
from models.article import ArticleRequest


class TestResearchAgent:
    """Tests for ResearchAgent."""
    
    @patch('agents.research_agent.TavilyService')
    def test_research_success(self, mock_tavily):
        """Test successful research execution."""
        # Mock Tavily service
        mock_results = [
            SERPResult(rank=i, url=f"https://example.com/{i}", title=f"Title {i}", snippet=f"Snippet {i}")
            for i in range(1, 11)
        ]
        mock_tavily.return_value.search.return_value = mock_results
        
        # Execute research
        agent = ResearchAgent()
        result = agent.research("test topic")
        
        # Verify
        assert isinstance(result, SERPAnalysis)
        assert result.topic == "test topic"
        assert len(result.results) == 10
    
    @patch('agents.research_agent.TavilyService')
    def test_research_failure(self, mock_tavily):
        """Test research handles API failures."""
        mock_tavily.return_value.search.side_effect = Exception("API Error")
        
        agent = ResearchAgent()
        with pytest.raises(Exception, match="Research phase failed"):
            agent.research("test topic")


class TestAnalyzerAgent:
    """Tests for AnalyzerAgent."""
    
    @patch('agents.analyzer_agent.OpenAIService')
    def test_analysis_success(self, mock_openai):
        """Test successful SERP analysis."""
        # Mock OpenAI response
        mock_openai.return_value.generate_structured_data.return_value = {
            "common_themes": ["theme1", "theme2", "theme3"],
            "primary_keyword": "test keyword",
            "secondary_keywords": ["keyword1", "keyword2"],
            "content_patterns": ["pattern1", "pattern2"]
        }
        
        # Create test SERP analysis
        serp_analysis = SERPAnalysis(
            topic="test topic",
            results=[
                SERPResult(rank=1, url="https://example.com", title="Test", snippet="Test snippet")
            ]
        )
        
        # Execute analysis
        agent = AnalyzerAgent()
        result = agent.analyze(serp_analysis)
        
        # Verify
        assert len(result.common_themes) == 3
        assert result.primary_keyword == "test keyword"
        assert len(result.secondary_keywords) == 2


class TestOutlinerAgent:
    """Tests for OutlinerAgent."""
    
    @patch('agents.outliner_agent.OpenAIService')
    def test_outline_creation(self, mock_openai):
        """Test outline creation."""
        # Mock OpenAI response
        mock_openai.return_value.generate_structured_data.return_value = {
            "h1_title": "Test Article Title",
            "target_audience": "Test audience",
            "content_angle": "Test angle",
            "sections": [
                {
                    "heading": "Section 1",
                    "estimated_word_count": 200,
                    "key_points": ["point1", "point2"],
                    "subsections": [
                        {
                            "heading": "Subsection 1.1",
                            "estimated_word_count": 100,
                            "key_points": ["point1"]
                        }
                    ]
                }
            ],
            "total_estimated_word_count": 1500
        }
        
        # Create test SERP analysis
        serp_analysis = SERPAnalysis(
            topic="test topic",
            results=[],
            common_themes=["theme1"],
            primary_keyword="test keyword",
            secondary_keywords=["keyword1"]
        )
        
        # Execute outline creation
        agent = OutlinerAgent()
        result = agent.create_outline(serp_analysis, 1500)
        
        # Verify
        assert isinstance(result, ArticleOutline)
        assert result.h1_title == "Test Article Title"
        assert len(result.sections) > 0


class TestWriterAgent:
    """Tests for WriterAgent."""
    
    @patch('agents.writer_agent.OpenAIService')
    def test_article_writing(self, mock_openai):
        """Test article writing."""
        # Mock OpenAI responses
        mock_openai.return_value.generate_structured_data.side_effect = [
            {  # SEO metadata
                "title_tag": "Test Title",
                "meta_description": "Test description"
            },
            {  # Internal links
                "links": [
                    {
                        "anchor_text": "test link",
                        "target_page": "test page",
                        "context": "test context"
                    }
                ]
            },
            {  # External references
                "references": [
                    {
                        "anchor_text": "test ref",
                        "target_url": "https://example.com",
                        "context": "test context"
                    }
                ]
            }
        ]
        
        mock_openai.return_value.generate_text.return_value = "Test content " * 50
        
        # Create test outline
        outline = ArticleOutline(
            h1_title="Test Title",
            primary_keyword="test keyword",
            sections=[
                OutlineSection(
                    heading="Section 1",
                    level=2,
                    subsections=[],
                    estimated_word_count=200,
                    key_points=["point1"]
                )
            ],
            total_estimated_word_count=1500
        )
        
        # Execute writing
        agent = WriterAgent()
        result = agent.write_article(outline, "test topic")
        
        # Verify
        assert result.topic == "test topic"
        assert result.total_word_count > 0
        assert len(result.sections) > 0
