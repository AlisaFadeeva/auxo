# app/core/config.py
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Для начала используем SQLite локально
    DATABASE_URL: str = "sqlite:///./auxo.db"

    class Config:
        env_file = ".env"


settings = Settings()
