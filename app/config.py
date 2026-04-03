import logging
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

APP_ROOT = Path(__file__).resolve().parents[1]

_logger = logging.getLogger("app.config")


class Settings(BaseSettings):
    app_name: str = "Paperclip Dev Factory"
    environment: str = "development"
    log_level: str = "INFO"
    openai_api_key: str | None = None
    openai_model: str = "gpt-5.4"
    openai_reasoning_effort: str = "medium"
    paperclip_base_url: str | None = None
    paperclip_company_id: str | None = None
    paperclip_agent_model: str = "gpt-5.4-mini"
    paperclip_agent_workdir: str = "."
    database_path: Path = Path("./data/factory.db")

    model_config = SettingsConfigDict(
        env_file=str(APP_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    def log_startup_info(self) -> None:
        paperclip_ready = bool(self.paperclip_base_url and self.paperclip_company_id)
        _logger.info("environment=%s", self.environment)
        _logger.info("openai_api_key=%s", "configured" if self.openai_api_key else "not set")
        _logger.info("paperclip=%s", "configured" if paperclip_ready else "dry-run mode")
        _logger.info("database_path=%s", self.database_path)


def get_settings() -> Settings:
    return Settings()
