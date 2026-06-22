from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://darkatlas_user:darkatlas_password@db:5432/darkatlas_db"
    DATABASE_URL_SYNC: str = "postgresql://darkatlas_user:darkatlas_password@db:5432/darkatlas_db"
    API_KEY: str = "secret-key-12345"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()
