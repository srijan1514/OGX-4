import os
from pathlib import Path
from pydantic import BaseModel
from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
load_dotenv(REPO_ROOT / ".env")

class Settings:
    PROJECT_NAME: str = "VYRO-X"
    PROJECT_TAGLINE: str = "Human Intelligence. Agent Evolution."
    HERO_HEADING: str = "Work with AI. Stay in Control."
    API_V1_STR: str = "/api"
    
    SECRET_KEY: str = os.getenv("SECRET_KEY", "vyrox-super-secret-production-key-change-in-prod-2026-xyz")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", f"sqlite:///{REPO_ROOT / 'data' / 'vyrox.db'}")
    
    # LLM Settings
    LLM_API_KEY: str = os.getenv("LLM_API_KEY", "").strip()
    LLM_MODEL: str = os.getenv("LLM_MODEL", "gemini-2.5-flash").strip()
    LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.3"))
    
    # Model storage path
    ML_MODELS_DIR: Path = REPO_ROOT / "data" / "models"

settings = Settings()
