"""Local application settings; IBM settings are added at the integration milestone."""

from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[1] / ".env",
        extra="ignore",
    )

    app_env: str = "development"
    app_port: int = Field(default=8000, ge=1, le=65535)
    frontend_origin: str = "http://localhost:5173"

    wxo_instance_url: str = ""
    wxo_api_key: SecretStr | None = None
    wxo_agent_id: str = "a3e59d45-70b9-4ad0-a8fa-a2996ba52334"
    wxo_enable_assessments: bool = False
    wxo_timeout_seconds: float = Field(default=120, ge=1, le=180)
    wxo_poll_seconds: float = Field(default=1, ge=0, le=5)
