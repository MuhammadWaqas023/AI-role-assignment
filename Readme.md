# SEO Article Generator System

An intelligent Python backend service that automatically generates SEO-optimized articles by analyzing top-ranking search results and creating similar high-quality content using an agent-based architecture.

## Features

- **Automated Research**: Fetches top 10 Google search results using Tavily API.
- **Grounding in Reality**: Extracts REAL-world data, statistics, and entities from search results to ensure factual accuracy.
- **Hallucination-Free Linking**: Uses strictly real URLs found in SERP data for all external references.
- **Anti-Keyword Stuffing**: Automatically generates and uses synonyms and variations of the primary keyword to maintain natural writing flow.
- **Embedded Linking Strategy**: Naturally weaves 3-5 internal links and 2-4 authoritative external references into the text using contextual anchors.
- **AI-Powered Analysis**: Extracts themes, entities, and competitive patterns using grounded SERP data.
- **Intelligent Outlining**: Creates structures with proper hierarchy tailored to real-world findings and target word counts.
- **Title Preservation**: Maintains exact topic wording (e.g., "Best Tools for Beginners") without AI rephrasing.
- **FAQ Generation**: Creates 5-7 FAQ items targeting Google's "People Also Ask" using keyword variations.
- **Integrated Quality Scorer**: Every article includes an AI Quality Assessment with scores for Readability, SEO, Grounding, and Engagement.
- **Job Persistence**: Saves progress at each phase with full PostgreSQL support and resume capability.

## 🛠️ Tools & Technologies

- **Python 3.8+**: Core programming language
- **Pydantic**: Data validation and settings management
- **SQLAlchemy**: Database ORM
- **PostgreSQL**: Production-grade relational database
- **Tavily API**: Real-time search engine results (1000 free searches/month)
- **OpenAI GPT-4**: Content generation and analysis
- **pytest**: Testing framework

##  Prerequisites

Before you begin, you'll need:

1. **Python 3.8 or higher** installed on your system
2. **PostgreSQL database** (see [POSTGRES_SETUP.md](POSTGRES_SETUP.md) for installation)
3. **Tavily API Key**: Sign up at [https://tavily.com](https://tavily.com) (free tier: 1000 searches/month)
4. **OpenAI API Key**: Get your key from [https://platform.openai.com](https://platform.openai.com) (requires GPT-4 access)

##  Quick Start (15-Minute Setup)

### 1. Clone or Download the Project

```bash
cd assignment
```

### 2. Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Set Up PostgreSQL Database

See [POSTGRES_SETUP.md](POSTGRES_SETUP.md) for detailed instructions. Quick setup with Docker:

```bash
# Run PostgreSQL in Docker
docker run --name seo-postgres \
  -e POSTGRES_PASSWORD=mypassword \
  -e POSTGRES_DB=seo_articles \
  -p 5432:5432 \
  -d postgres:15
```

Or install PostgreSQL locally from https://www.postgresql.org/download/

### 4. Configure Environment Variables

Copy the example environment file:

```bash
copy .env.example .env  # Windows
# or
cp .env.example .env    # macOS/Linux
```

Edit `.env` and add your API keys and database connection:

```env
TAVILY_API_KEY=your_tavily_api_key_here
OPENAI_API_KEY=your_openai_api_key_here
DATABASE_URL=postgresql://postgres:mypassword@localhost:5432/seo_articles
```

### 5. Run Your First Article Generation

```bash
python main.py
```

The system will prompt you for input:

```
 Enter the article topic: best productivity tools for remote teams
 Target word count (press Enter for default 1500): 
 Language code (press Enter for default 'en'): 

 Starting article generation...
```

The generated article will be saved as a markdown file in your project directory.

##  Usage Examples

### Interactive Mode (Recommended)

Simply run the main script and follow the prompts:

```bash
python main.py
```

**Interactive Session:**
```
 Enter the article topic: How to choose the right CRM software
 Target word count (press Enter for default 1500): 2000
 Language code (press Enter for default 'en'): 

 Starting article generation...
 Phase 1: Researching topic with Tavily...
 Found 10 search results
 Phase 2: Analyzing SERP data with GPT-4...
 Extracted 8 common themes and 12 keywords
 Phase 3: Creating article outline...
 Generated outline with 9 H2 sections
 Phase 4: Writing article content...
 Generated 3,382 word article
 Phase 5: Validating SEO compliance...
 Quality score: 95/100

 Article saved: with article name .md
 Job ID: 4b573cca-d5a2-4e7d-a7b5-c609d849868c
```

### Programmatic Usage

```python
from main import ArticleGenerator
from models import ArticleRequest

# Create article request
request = ArticleRequest(
    topic="best productivity tools for remote teams",
    target_word_count=1500,
    language="en"
)

# Generate article
generator = ArticleGenerator()
job_id, article = generator.generate_article(request)

# Save to file
with open(f"article_{job_id}.md", "w", encoding="utf-8") as f:
    f.write(article.to_markdown())

print(f"Article generated! Job ID: {job_id}")
print(f"Word count: {article.total_word_count}")
print(f"Quality score: {article.keyword_analysis.primary_keyword_density}%")
```

### Resume a Failed Job

```python
from main import ArticleGenerator

# Resume a job that failed or was interrupted
generator = ArticleGenerator()
article = generator.resume_job("your-job-id-here")

print(f"Resumed article: {article.total_word_count} words")
```

### Custom Configuration

```python
from models import ArticleRequest

# Generate a longer article in Spanish
request = ArticleRequest(
    topic="mejores herramientas de productividad",
    target_word_count=2000,
    language="es"
)

generator = ArticleGenerator()
job_id, article = generator.generate_article(request)
```

## Example Output

**Input Topic:** "Best coding bootcamps for career changers"

**Generated Output:**
- **Professional Length**: Targeted 1500 words, delivered 1624 words (Optimal SEO range).
- **Grounded Content**: Includes real-world statistics (e.g., "15% projected growth in tech employment").
- **1 H1 Title**: Preserves exact user topic.
- **Natural Linking**: 4 external references to authoritative sources (Course Report, Career Karma, etc.) embedded naturally in text.
- **Safe Internal Links**: Uses relative slugs (e.g., `/best-web-development-courses`) instead of placeholder URLs.
- **Keyword Diversity**: Used 5 synonyms (e.g., "career switchers", "tech bootcamps for beginners") to avoid stuffing.
- **7 Comprehensive FAQs**: Directly targeting search intent.
- **Quality Score**: 62-95/100 (Based on rigorous AI editor assessment).

**Article Structure:**
```
# How to choose the right CRM software for your business

## Understanding Your Business Needs and Goals
   ### Defining CRM Objectives
   ### Analyzing Business Size and Industry Needs

## Evaluating Key CRM Features
   ### Core vs. Advanced Features
   ### AI-Powered CRM Solutions

## Budget Considerations for CRM Software
   ### CRM Pricing Models Explained
   ### Assessing Value for Money

[... 6 more H2 sections with subsections ...]

## Frequently Asked Questions (FAQ)
   - What factors should I consider when choosing a CRM?
   - How do I determine which CRM features are essential?
   [... 5 more FAQs ...]
```

**Keyword Analysis:**
- Primary Keyword: "CRM software" 
- Occurrences: 42 times
- Density: 1.24% (within optimal 0.5-2.5% range)
- Secondary Keywords: CRM, business, tools, features, integration

**Full example article:** See `examples/example_article.md` in the repository

##  Architecture

The system uses an **agent-based architecture** where specialized agents handle different phases:

```
┌─────────────────────────────────────────────────────────────┐
│                    Article Generator                         │
│                   (Main Orchestrator)                        │
└─────────────────────────────────────────────────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
        ▼                   ▼                   ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│   Research   │───▶│   Analyzer   │───▶│   Outliner   │
│    Agent     │    │    Agent     │    │    Agent     │
└──────────────┘    └──────────────┘    └──────────────┘
   (Tavily API)       (GPT-4 JSON)        (GPT-4 JSON)
        │                   │                   │
        └───────────────────┼───────────────────┘
                            ▼
                    ┌──────────────┐
                    │    Writer    │
                    │    Agent     │
                    └──────────────┘
                       (GPT-4 Text)
                            │
                            ▼
                    ┌──────────────┐
                    │     SEO      │
                    │  Validator   │
                    └──────────────┘
                            │
                            ▼
                    ┌──────────────┐
                    │   Database   │
                    │ (PostgreSQL) │
                    └──────────────┘
```

### Agent Responsibilities

1. **ResearchAgent**: Fetches top 10 search results and snippets from Tavily.
2. **AnalyzerAgent**: Extracts specific themes, real-world tools, and authoritative URLs from SERP data.
3. **OutlinerAgent**: Plans article structure, defines word count distribution, and generates keyword synonyms.
4. **WriterAgent**: Generates content grounded in SERP snippets, embedding real numbers, stats, and validated links.
5. **ScorerAgent**: Evaluates final output against professional editorial standards.
6. **SEOValidator**: Validates article against 10+ SEO metrics and reporting requirements.

### Data Flow

```
User Request → Job Created (DB) → Research Phase → Analysis Phase → 
Outline Phase → Writing Phase → Validation Phase → Completed Article (DB)
```

Each phase saves its results to the database, enabling **resume capability** if the process crashes.

##  Configuration Options

Edit `.env` to customize behavior:

```env
# Article Configuration
DEFAULT_MIN_WORD_COUNT=1200      # Minimum acceptable word count
DEFAULT_MAX_WORD_COUNT=2000      # Maximum acceptable word count
DEFAULT_LANGUAGE=en              # Default language code

# SEO Configuration
MIN_KEYWORD_DENSITY=0.5          # Minimum keyword density (%)
MAX_KEYWORD_DENSITY=2.5          # Maximum keyword density (%)
MIN_INTERNAL_LINKS=3             # Minimum internal link suggestions
MAX_INTERNAL_LINKS=5             # Maximum internal link suggestions
MIN_EXTERNAL_LINKS=2             # Minimum external references
MAX_EXTERNAL_LINKS=4             # Maximum external references

# OpenAI Configuration
OPENAI_MODEL=gpt-4-turbo-preview # GPT model to use
OPENAI_TEMPERATURE=0.7           # Creativity level (0.0-1.0)
```

##  Testing

Run the test suite:

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_agents.py

# Run with coverage
pytest --cov=.
```

##  Project Structure

```
assignment/
├── agents/                 # Specialized agents
│   ├── research_agent.py   # SERP research
│   ├── analyzer_agent.py   # Theme/keyword extraction
│   ├── outliner_agent.py   # Article structure
│   └── writer_agent.py     # Content generation
├── config/                 # Configuration
│   └── settings.py         # Environment settings
├── database/               # Database layer
│   ├── connection.py       # SQLAlchemy setup
│   └── models.py           # Job model
├── models/                 # Pydantic data models
│   ├── article.py          # Article models
│   ├── serp.py             # SERP models
│   ├── outline.py          # Outline models
│   └── validation.py       # Validation models
├── services/               # External API services
│   ├── tavily_service.py   # Tavily integration
│   ├── openai_service.py   # OpenAI integration
│   └── job_service.py      # Database operations
├── validation/             # SEO validation
│   └── seo_validator.py    # Validation logic
├── tests/                  # Test suite
│   ├── test_agents.py      # Agent tests
│   ├── test_integration.py # Integration tests
│   └── test_validation.py  # Validation tests
├── examples/               # Example files
│   ├── example_input.json  # Sample request
│   └── example_output.json # Sample output
├── main.py                 # Main orchestrator
├── requirements.txt        # Dependencies
├── .env.example            # Environment template
└── README.md               # This file
```

##  Troubleshooting

### "API key not found" Error

**Problem**: Missing or invalid API keys in `.env` file.

**Solution**: 
1. Ensure `.env` file exists in the project root
2. Verify API keys are correctly copied (no extra spaces)
3. Restart your terminal/IDE after updating `.env`

### "Rate limit exceeded" Error

**Problem**: Too many API calls to Tavily or OpenAI.

**Solution**:
- **Tavily**: Free tier allows 1000 searches/month. Wait or upgrade.
- **OpenAI**: Check your usage limits at platform.openai.com

### "Model not found" Error

**Problem**: Your OpenAI account doesn't have GPT-4 access.

**Solution**:
1. Upgrade to a paid OpenAI account
2. Or change `OPENAI_MODEL` in `.env` to `gpt-3.5-turbo` (lower quality)

### Database Connection Error

**Problem**: Cannot connect to PostgreSQL database.

**Solution**:
1. Ensure PostgreSQL is running: `docker ps` (if using Docker) or `sudo systemctl status postgresql` (Linux)
2. Verify DATABASE_URL in `.env` matches your PostgreSQL credentials
3. Check PostgreSQL is listening on port 5432: `netstat -an | grep 5432`
4. Test connection: `psql -h localhost -U postgres -d seo_articles`
5. See [POSTGRES_SETUP.md](POSTGRES_SETUP.md) for detailed troubleshooting

### Import Errors

**Problem**: Missing dependencies or wrong Python version.

**Solution**:
```bash
# Ensure virtual environment is activated
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt --upgrade
```

##  Cost Estimation

**Per Article Generation**:
- **Tavily API**: 1 search (free tier: 1000/month)
- **OpenAI API**: ~5-8 API calls
  - Analysis: ~500 tokens ($0.01)
  - Outline: ~800 tokens ($0.02)
  - Writing: ~3000 tokens ($0.06)
  - Metadata/Links: ~500 tokens ($0.01)
  - **Total**: ~$0.10-0.30 per article

**Monthly Costs** (100 articles):
- Tavily: Free (within 1000 searches)
- OpenAI: ~$10-30

##  Contributing

This is a production-ready system. To extend it:

1. Add new agents in `agents/` directory
2. Create new Pydantic models in `models/`
3. Add validation rules in `validation/seo_validator.py`
4. Write tests for new features

##  License

This project is provided as-is for educational and commercial use.

##  Support

For issues or questions:
1. Check the **Troubleshooting** section above
2. Review example files in `examples/`
3. Run tests to verify setup: `pytest`

---

**Built  using Python, Tavily, and OpenAI GPT-4**