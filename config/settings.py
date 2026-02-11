from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # API Keys
    tavily_api_key: str
    openai_api_key: str
    
    # OpenAI Configuration
    openai_model: str = "gpt-4-turbo-preview"
    openai_temperature: float = 0.7
    
    # Article Configuration
    default_min_word_count: int = 1200
    default_max_word_count: int = 2000
    default_language: str = "en"
    
    # SEO Configuration
    min_keyword_density: float = 0.5
    max_keyword_density: float = 2.5
    min_internal_links: int = 3
    max_internal_links: int = 5
    min_external_links: int = 2
    max_external_links: int = 4
    
    # Database
    database_url: str = "postgresql://postgres:password@localhost:5432/seo_articles"
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )


# Global settings instance
settings = Settings()
