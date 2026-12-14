from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="PP_", extra="ignore")

    app_name: str = "Lumira API"
    database_url: str = f"sqlite:///{BASE_DIR / 'data' / 'lumira.db'}"
    secret_key: str = "dev-secret-lumira-jangan-dipakai-di-produksi"
    session_days: int = 14
    dev_auth: bool = True
    seed_on_start: bool = True

    frontend_url: str = "http://localhost:3000"
    api_public_url: str = "http://localhost:8000"
    cookie_secure: bool = False

    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = "http://localhost:8000/api/auth/google/callback"

    admin_key: str = "admin-dev"


@lru_cache
def get_settings() -> Settings:
    return Settings()
