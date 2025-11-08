from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings and configuration"""

    # App settings
    APP_NAME: str = "CHYP Intake System"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    ENVIRONMENT: str = "development"

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://user:password@localhost:5432/chyp_intake"

    # OpenAI / LLM
    OPENAI_API_KEY: str
    OPENAI_MODEL: str = "gpt-4-turbo-preview"

    # Apify (Web Scraping)
    APIFY_API_KEY: str = ""

    # Twilio (Voice AI)
    TWILIO_ACCOUNT_SID: str = ""
    TWILIO_AUTH_TOKEN: str = ""
    TWILIO_PHONE_NUMBER: str = ""

    # Deepgram (Speech-to-Text)
    DEEPGRAM_API_KEY: str = ""

    # Vector Database
    CHROMA_PERSIST_DIRECTORY: str = "./chroma_db"
    CHROMA_COLLECTION_NAME: str = "youth_intake"

    # Security
    SECRET_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # CORS (comma-separated string)
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost:5173"

    # Scraping
    SCRAPING_USER_AGENT: str = "CHYP-ResourceBot/1.0"

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
