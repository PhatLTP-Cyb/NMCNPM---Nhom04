from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str
    jwt_secret: str
    redis_url: str | None = None  # để trống: task Celery chạy ngay trong tiến trình API
    access_token_minutes: int = 30
    refresh_token_days: int = 7


settings = Settings()
