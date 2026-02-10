from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    # Database
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/app_db"

    # App
    APP_TITLE: str = "Wallet API"
    APP_VERSION: str = "1.0.0"


settings = Settings()
