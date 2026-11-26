import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List

class Settings(BaseSettings):
    ENVIRONMENT: str = "development"
    PROJECT_NAME: str = "Éclairage Public - Safi"
    API_V1_STR: str = "/api"

    # Database
    DATABASE_URL: str = "sqlite:///./safi_eclairage.db"

    # Security & Auth
    JWT_SECRET: str = "safi_super_secret_jwt_key_at_least_32_chars_long_2026"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 jours
    SESSION_COOKIE_NAME: str = "safi_ep_session"
    CSRF_COOKIE_NAME: str = "safi_ep_csrf"
    
    # Rate Limiting
    LOGIN_RATE_LIMIT: str = "5/minute"

    # Initial Single Admin
    ADMIN_INITIAL_USERNAME: str = "admin"
    ADMIN_INITIAL_PASSWORD: str = "SafiEclairage2026!"
    ADMIN_INITIAL_EMAIL: str = "eclairage@commune-safi.ma"

    # Storage
    STORAGE_DIR: str = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "storage"))
    MAX_UPLOAD_SIZE_MB: int = 10
    ALLOWED_EXTENSIONS: List[str] = ["jpg", "jpeg", "png", "webp"]

    # CORS
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    @property
    def cors_origins(self) -> List[str]:
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",") if origin.strip()]

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT.lower() == "production"

settings = Settings()

