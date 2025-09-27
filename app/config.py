from pydantic_settings import BaseSettings
class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite+aiosqlite:///./app.db"
    WEBHOOK_SHARED_SECRET: str = "test_secret"
settings = Settings()