import os
from functools import lru_cache
from dotenv import load_dotenv

load_dotenv()


def _resolve_database_url(is_vercel: bool) -> str:
    raw = os.getenv("DATABASE_URL", "").strip()
    if not raw:
        return "sqlite:////tmp/studytrack.db" if is_vercel else "sqlite:///./studytrack.db"
    if raw.startswith("postgres://"):
        return raw.replace("postgres://", "postgresql://", 1)
    return raw


def _resolve_cors_origins() -> list[str]:
    origins = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000",
        ).split(",")
        if origin.strip()
    ]
    vercel_url = os.getenv("VERCEL_URL", "").strip()
    if vercel_url:
        origin = vercel_url if vercel_url.startswith("http") else f"https://{vercel_url}"
        if origin not in origins:
            origins.append(origin)
    return origins


class Settings:
    PROJECT_NAME: str = "StudyTrack – Smart Syllabus Tracker & Daily Study Planner"
    IS_VERCEL: bool = bool(os.getenv("VERCEL"))
    DATABASE_URL: str = _resolve_database_url(IS_VERCEL)
    JWT_SECRET: str = os.getenv("JWT_SECRET", "studytrack-super-secret-key-2026")
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "10080"))
    OWNER_EMAILS: list[str] = [
        email.strip().lower()
        for email in os.getenv("OWNER_EMAILS", "").split(",")
        if email.strip()
    ]
    OWNER_SETUP_KEY: str = os.getenv("OWNER_SETUP_KEY", "").strip()
    CORS_ORIGINS: list[str] = _resolve_cors_origins()


@lru_cache
def get_settings() -> Settings:
    return Settings()
