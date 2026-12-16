from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.config import get_settings
from app.database import Base, engine, ensure_schema_updates, sync_configured_owners
from app.routers import analytics_router, auth_router, logs_router, owner_router, planner_router, syllabus_router
from app.seed_data import sync_default_syllabus_for_all_users

settings = get_settings()

Base.metadata.create_all(bind=engine)
ensure_schema_updates()
sync_configured_owners()
sync_default_syllabus_for_all_users()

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
app.include_router(owner_router.router)


@app.get("/api/health")
def health_check():
    return {"status": "ok", "app": "StudyTrack"}


# Serve built React SPA in production (when frontend/dist exists)
FRONTEND_DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"
if FRONTEND_DIST.exists():
    assets_dir = FRONTEND_DIST / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    @app.exception_handler(StarletteHTTPException)
    async def spa_fallback(request: Request, exc: StarletteHTTPException):
        if exc.status_code == 404 and request.method == "GET" and not request.url.path.startswith("/api"):
            rel_path = request.url.path.lstrip("/")
            candidate = FRONTEND_DIST / rel_path
            if rel_path and candidate.is_file():
                return FileResponse(str(candidate))
            return FileResponse(str(FRONTEND_DIST / "index.html"))
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})
