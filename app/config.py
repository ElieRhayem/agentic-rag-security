from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):

    app_name: str = "University Policy Assistant"
    app_env: str = "development"
    app_host: str = "127.0.0.1"
    app_port: int = 8000

    ollama_base_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "qwen3:4b"

    ollama_expected_digest: str = Field(
        default="359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7",
        pattern=r"^[0-9a-f]{64}$",
    )

    ollama_timeout_seconds: int = Field(
        default=180,
        gt=0,
    )

    ollama_temperature: float = Field(
        default=0.0,
        ge=0.0,
        le=2.0,
    )

    ollama_context_window: int = Field(
        default=4096,
        gt=0,
    )

    ollama_max_tokens: int = Field(
        default=2048,
        gt=0,
    )

    ollama_keep_alive: str = "10m"
    ollama_think: bool = False

        # Web authentication configuration
    session_cookie_name: str = "university_session"

    session_ttl_seconds: int = Field(
        default=3600,
        gt=0,
    )

    session_cookie_secure: bool = False

    app_https_enabled: bool = False

    action_ttl_seconds: int = Field(
        default=300,
        gt=0,
    )

    # Aggregate resource protection

    chat_rate_limit: int = Field(default=10, gt=0)
    chat_rate_window_seconds: int = Field(default=60, gt=0)

    chat_user_concurrency: int = Field(default=1, gt=0)
    chat_global_concurrency: int = Field(default=2, gt=0)

    max_pending_actions_per_user: int = Field(default=3, gt=0)

    ticket_creation_limit: int = Field(default=10, gt=0)
    ticket_creation_window_seconds: int = Field(default=3600, gt=0)


    # Authentication throttling
    login_failure_limit: int = Field(default=5, gt=0)
    login_failure_window_seconds: int = Field(default=300, gt=0)

    login_ip_rate_limit: int = Field(default=30, gt=0)
    login_ip_window_seconds: int = Field(default=300, gt=0)

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:

    return Settings()