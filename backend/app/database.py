from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import declarative_base, sessionmaker

from app.config import get_settings

settings = get_settings()

connect_args = {}
if settings.DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def ensure_schema_updates() -> None:
    """Apply additive schema migrations for existing SQLite/PostgreSQL databases."""
    inspector = inspect(engine)
    if "users" not in inspector.get_table_names():
        return
    user_cols = {col["name"] for col in inspector.get_columns("users")}
    if "role" not in user_cols:
        with engine.begin() as conn:
            conn.execute(text("ALTER TABLE users ADD COLUMN role VARCHAR(20) NOT NULL DEFAULT 'student'"))


def sync_configured_owners() -> None:
    """Promote any configured OWNER_EMAILS accounts to owner on startup."""
    if not settings.OWNER_EMAILS:
        return
    from app.models import User

    db = SessionLocal()
    try:
        owners = db.query(User).filter(User.email.in_(settings.OWNER_EMAILS)).all()
        changed = False
        for user in owners:
            if user.role != "owner":
                user.role = "owner"
                changed = True
        if changed:
            db.commit()
    finally:
        db.close()


def get_db():
    """Yield a SQLAlchemy database session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
