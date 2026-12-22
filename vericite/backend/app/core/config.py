from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str
    jwt_secret: str
    redis_url: str | None = None  # để trống: task Celery chạy ngay trong tiến trình API
    access_token_minutes: int = 30
    refresh_token_days: int = 7
    # Địa chỉ giao diện, dùng để ghép liên kết kích hoạt (chưa có SMTP: liên kết ghi ra log)
    app_base_url: str = "http://localhost:5173"

    # Dịch vụ ngoài (LLM & CSDL học thuật)
    gemini_api_key: str | None = None
    gemini_model: str = "gemini-3.5-flash-lite"
    academic_backend: str = "multi"  # "multi" (CrossRef+S2+OpenAlex), "crossref", hoặc "fake"
    crossref_mailto: str | None = None
    semantic_scholar_api_key: str | None = None
    openalex_api_key: str | None = None
    academic_cache_ttl_seconds: int = 604800  # 7 ngày (GĐ-04)
    academic_not_found_ttl_seconds: int = 86400  # 24 giờ cho kết quả không tìm thấy
    external_timeout_seconds: float = 15.0


settings = Settings()
