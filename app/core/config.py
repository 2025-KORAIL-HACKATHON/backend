from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "KorailTalk Travel & Pass API"
    APP_ENV: str = "development"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"

    DATABASE_URL: str = "postgresql://korail:korail1234@localhost:5432/korail_talk?schema=public"

    JWT_SECRET_KEY: str = "korail-dev-secret-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    ALLOW_TEST_USER_HEADER: bool = True
    DEFAULT_TEST_USER_ID: str = "user_demo_001"

    CORS_ORIGINS: str = "http://localhost:3000,https://your-site-name.netlify.app"
    CORS_ORIGIN_REGEX: str = r"https://.*\.netlify\.app"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
