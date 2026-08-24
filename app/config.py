# app/config.py
from pydantic_settings import BaseSettings
from pydantic import Field, field_validator
from typing import List, Optional
import os

class Settings(BaseSettings):
    """Настройки приложения - автоматически загружаются из .env"""
    # Базовые настройки
    APP_NAME: str = Field("Tender Tracker", env="APP_NAME")
    APP_VERSION: str = Field("1.0.0", env="APP_VERSION")
    DEBUG: bool = Field(True, env="DEBUG")
    SECRET_KEY: str = Field(..., env="SECRET_KEY")
    LOG_LEVEL: str = Field("INFO", env="LOG_LEVEL")
    
    # БД
    POSTGRES_USER: str = Field(..., env="POSTGRES_USER")
    POSTGRES_PASSWORD: str = Field(..., env="POSTGRES_PASSWORD")
    POSTGRES_DB: str = Field(..., env="POSTGRES_DB")
    POSTGRES_HOST: str = Field("db", env="POSTGRES_HOST")
    POSTGRES_PORT: int = Field(5432, env="POSTGRES_PORT")
    
    @property
    def DATABASE_URL(self) -> str:
        """Формируем URL БД из переменных"""
        return f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
    
    @property
    def DATABASE_SYNC_URL(self) -> str:
        """Синхронный URL для Alembic"""
        return f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
    
    # Redis
    REDIS_HOST: str = Field("redis", env="REDIS_HOST")
    REDIS_PORT: int = Field(6379, env="REDIS_PORT")
    REDIS_PASSWORD: str = Field("", env="REDIS_PASSWORD")
    REDIS_DB: int = Field(0, env="REDIS_DB")
    
    @property
    def REDIS_URL(self) -> str:
        """Формируем URL Redis"""
        if self.REDIS_PASSWORD:
            return f"redis://:{self.REDIS_PASSWORD}@{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
    
    APP_HOST: str = Field("0.0.0.0", env="APP_HOST")
    APP_PORT: int = Field(8000, env="APP_PORT")
    WORKERS: int = Field(4, env="WORKERS")
    
    ALLOWED_ORIGINS: str = Field(
        "http://localhost:3000,http://localhost:8000",
        env="ALLOWED_ORIGINS"
    )
    
    @property
    def ALLOWED_ORIGINS_LIST(self) -> List[str]:
        """Преобразуем строку в список"""
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",")]

    ADMIN_USER: str = Field("admin", env="ADMIN_USER")
    ADMIN_PASSWORD: str = Field("admin123", env="ADMIN_PASSWORD")

    @field_validator("SECRET_KEY")
    @classmethod
    def validate_secret_key(cls, v: str) -> str:
        if len(v) < 32:
            raise ValueError("SECRET_KEY must be at least 32 characters")
        return v
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True
        extra = "ignore"  # Игнорируем лишние переменные

# Единственный экземпляр настроек
settings = Settings()