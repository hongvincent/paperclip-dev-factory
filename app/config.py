from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

APP_ROOT = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    app_name: str = "Paperclip Dev Factory"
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


def get_settings() -> Settings:
    return Settings()
