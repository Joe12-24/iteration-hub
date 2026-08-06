from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "development"
    app_secret_key: str = "change-me"

    hub_database_url: str = "postgresql+asyncpg://hub:hub@localhost:5433/iteration_hub"
    sqlite_filename: str = "iteration_hub.db"
    mindsearch_database_url: str = ""
    redis_url: str = "redis://localhost:6379/0"

    bailian_agent_url: str = ""
    bailian_create_session_url: str = ""
    bailian_token: str = ""
    bailian_agent_code: str = ""
    bailian_agent_version: str = ""

    ckp_api_url: str = ""
    ckp_app_id: str = ""
    ckp_app_secret: str = ""

    lark_webhook_url: str = ""

    sync_cron: str = "0 6 * * 1"
    sla_check_cron: str = "0 9 * * *"


settings = Settings()
