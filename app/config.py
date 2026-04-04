from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    football_data_api_key: str = Field(default="")
    default_competition: str = Field(default="PL")
    model_path: str = Field(default="models/over25_model.joblib")
    cache_ttl_seconds: int = Field(default=180)
    historical_csv_url: str = Field(
        default="https://www.football-data.co.uk/mmz4281/2526/E0.csv"
    )

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    @property
    def model_file(self) -> Path:
        return Path(self.model_path)

    @field_validator("default_competition")
    @classmethod
    def validate_default_competition(cls, value: str) -> str:
        cleaned = value.strip().upper()
        if not cleaned or not cleaned.isalnum() or len(cleaned) > 6:
            raise ValueError("default_competition must be a short alphanumeric code (e.g. PL).")
        return cleaned

    @field_validator("cache_ttl_seconds")
    @classmethod
    def validate_cache_ttl(cls, value: int) -> int:
        if value < 5 or value > 3600:
            raise ValueError("cache_ttl_seconds must be between 5 and 3600.")
        return value

    @field_validator("model_path")
    @classmethod
    def validate_model_path(cls, value: str) -> str:
        if not value.strip().endswith(".joblib"):
            raise ValueError("model_path must point to a .joblib file.")
        return value.strip()


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
