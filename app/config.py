from functools import lru_cache
from pathlib import Path

from pydantic import Field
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


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
