"""アプリケーション設定 - pydantic-settings."""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    """環境変数から読み込む設定."""

    model_config = SettingsConfigDict(
        env_file=str(PROJECT_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    anthropic_api_key: str = ""
    anthropic_model: str = "anthropic/claude-sonnet-4-5-20250929"

    output_dir: Path = PROJECT_ROOT / "output"
    log_level: str = "INFO"


settings = Settings()
