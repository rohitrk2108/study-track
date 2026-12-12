import os
from functools import lru_cache
from dotenv import load_dotenv

load_dotenv()


class Settings:
    PROJECT_NAME: str = "StudyTrack – Smart Syllabus Tracker & Daily Study Planner"
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./studytrack.db")
    JWT_SECRET: str = os.getenv("JWT_SECRET", "studytrack-super-secret-key-2026")
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "10080"))
    CORS_ORIGINS: list[str] = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000",
        ).split(",")
        if origin.strip()
    ]


@lru_cache
def get_settings() -> Settings:
    return Settings()
