
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    DATABASE_URL: str

    SECRET_KEY: str

    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # Optional secret credential used to provision organiser accounts.
    ORGANISER_SETUP_TOKEN: str | None = None

    CORS_ORIGINS: str = "http://127.0.0.1:5500,http://localhost:5500"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )


settings = Settings()
