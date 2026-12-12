from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import Base, engine
from app.routers import analytics_router, auth_router, logs_router, planner_router, syllabus_router

settings = get_settings()

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    description="Smart Syllabus Tracker & Daily Study Planner API for engineering students",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(syllabus_router.router)
app.include_router(logs_router.router)
app.include_router(planner_router.router)
app.include_router(analytics_router.router)


@app.get("/api/health")
def health_check():
    return {"status": "ok", "app": "StudyTrack"}
