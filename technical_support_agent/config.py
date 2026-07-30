from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    AGENT_NAME: str = "Technical Support Agent"
    AGENT_VERSION: str = "1.0.0"
    AGENT_DESCRIPTION: str = "Handles technical support diagnosis using RAG over enterprise troubleshooting documentation."

    HOST: str = "0.0.0.0" #excepts incoming connection on every interface
    AGENT_PORT: int = 8103

    HEARTBEAT_INTERVAL: int = 30

    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parent / ".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        env_prefix="TECH_SUPPORT_",
        extra="ignore",
    )

    @property
    def AGENT_URL_BASE(self) -> str:
        return f"http://localhost:{self.AGENT_PORT}"


settings = Settings()
