from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    AGENT_NAME: str = "Billing Agent"
    AGENT_VERSION: str = "1.0.0"
    AGENT_DESCRIPTION: str = "Handles billing records and refund requests, consulting Customer Profile Agent for tier information."

    HOST: str = "0.0.0.0"
    AGENT_PORT: int = 8104

    HEARTBEAT_INTERVAL: int = 30

    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parent / ".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        env_prefix="BILLING_",
        extra="ignore",
    )

    @property
    def AGENT_URL_BASE(self) -> str:
        return f"http://localhost:{self.AGENT_PORT}"


settings = Settings()
