from __future__ import annotations

from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql://postgres:password@localhost:5432/everyday_paper"

    # Redis
    redis_url: str = "redis://localhost:6379"

    # Claude CLI Configuration
    claude_cli_command: str = "claude"
    claude_cli_timeout: int = 30

    # JWT
    jwt_secret_key: str = "your-super-secret-jwt-key-change-in-production"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 1440

    # Task Scheduling
    paper_fetch_hour: int = 10  # Beijing time
    weekly_report_day: int = 6  # Sunday

    # arXiv API
    arxiv_delay_seconds: int = 3
    arxiv_max_results: int = 200

    # Email (optional)
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""

    # Application
    debug: bool = False
    cors_origins: List[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]

    # Timezone
    timezone: str = "Asia/Shanghai"

    class Config:
        env_file = ".env"


@lru_cache()
def get_settings() -> Settings:
    return Settings()