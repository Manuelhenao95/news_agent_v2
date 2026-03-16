from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # LLM
    google_api_key: str = Field(..., description="Google AI Studio API key para Gemini")

    # Search
    serpapi_key: str = Field(..., description="SerpApi key para búsqueda web")

    # News
    newsapi_key: str = Field(default="", description="NewsAPI key (opcional por ahora)")

    # App
    app_env: str = Field(default="development")
    log_level: str = Field(default="INFO")
    gemini_model: str = Field(default="gemini-2.5-flash")


settings = Settings()
