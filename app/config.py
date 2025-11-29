"""Configuration management for the application."""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # SERP API Configuration
    serp_api_key: str
    serp_api_provider: str = "serpapi"  # serpapi, dataforseo, valueserp
    
    # Groq Configuration
    groq_api_key: str
    groq_model: str = "llama-3.3-70b-versatile"  # llama-3.3-70b-versatile, llama-3.1-8b-instant, qwen/qwen3-32b, etc.
    
    # Application Configuration
    default_word_count: int = 1500
    default_language: str = "en"
    database_path: str = "./data/articles.db"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()

