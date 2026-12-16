import hmac
import json
from datetime import date, datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import urlsplit, urlunsplit

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import Response
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.auth import get_current_owner, get_current_user, hash_password
from app.config import get_settings
from app.database import engine, get_db
from app.models import Deadline, Module, PlannerTask, StudyLog, Subject, Topic, User
from app.schemas import OwnerClaimRequest, OwnerUserUpdate, UserOut

router = APIRouter(prefix="/api/owner", tags=["Owner & Developer Console"])
settings = get_settings()

TABLE_CONFIG: Dict[str, Dict[str, Any]] = {
    "users": {
        "model": User,
        "columns": [
            "id",
            "name",
            "email",
            "role",
            "college",
            "branch",
            "semester",
            "daily_target_hours",
            "created_at",
        ],
        "search_fields": ["name", "email", "college", "branch", "role"],
        "editable_fields": {
            "name": str,
            "college": str,
            "branch": str,
            "semester": int,
            "daily_target_hours": float,
            "role": str,
        },
        "user_col": "id",
    },
    "subjects": {
        "model": Subject,
        "columns": [
            "id",
            "user_id",
            "code",
            "name",
            "subject_type",
            "credits",
            "semester",
            "scheme",
            "revision_status",
            "exam_date",
            "created_at",
        ],
        "search_fields": ["code", "name", "subject_type", "revision_status"],
        "editable_fields": {
            "code": str,
            "name": str,
            "subject_type": str,
            "credits": int,
            "semester": int,
            "scheme": str,
            "revision_status": str,
            "exam_date": date,
            "personal_notes": str,
        },
        "user_col": "user_id",
    },
    "modules": {
        "model": Module,
        "columns": ["id", "subject_id", "number", "title", "module_type", "target_hours", "order_index"],
        "search_fields": ["title", "module_type"],
        "editable_fields": {
            "number": int,
            "title": str,
            "module_type": str,
            "target_hours": float,
            "order_index": int,
        },
        "user_col": None,
    },
    "topics": {
        "model": Topic,
        "columns": [
            "id",
            "subject_id",
            "module_id",
            "title",
            "difficulty",
            "status",
            "is_completed",
            "estimated_hours",
            "revision_status",
            "order_index",
            "completed_at",
        ],
        "search_fields": ["title", "difficulty", "status", "revision_status"],
        "editable_fields": {
            "title": str,
            "description": str,
            "difficulty": str,
            "status": str,
            "is_completed": bool,
            "estimated_hours": float,
            "revision_status": str,
            "notes": str,
        },
        "user_col": None,
    },
    "study_logs": {
        "model": StudyLog,
        "columns": [
            "id",
            "user_id",
            "subject_id",
            "module_id",
            "topic_id",
            "study_date",
            "duration_minutes",
            "status",
            "notes",
            "achievements",
            "pending_tasks",
            "created_at",
        ],
        "search_fields": ["status", "notes", "achievements", "pending_tasks"],
        "editable_fields": {
            "study_date": date,
            "duration_minutes": int,
            "status": str,
            "notes": str,
            "achievements": str,
            "pending_tasks": str,
        },
        "user_col": "user_id",
    },
    "planner_tasks": {
        "model": PlannerTask,
        "columns": [
            "id",
            "user_id",
            "subject_id",
            "topic_id",
            "title",
            "task_type",
            "scheduled_date",
            "due_date",
            "priority",
            "estimated_minutes",
            "is_completed",
            "notes",
        ],
        "search_fields": ["title", "task_type", "priority", "notes"],
        "editable_fields": {
            "title": str,
            "task_type": str,
            "scheduled_date": date,
            "due_date": date,
            "priority": str,
            "estimated_minutes": int,
            "is_completed": bool,
            "notes": str,
        },
        "user_col": "user_id",
    },
    "deadlines": {
        "model": Deadline,
        "columns": [
            "id",
            "user_id",
            "subject_id",
            "title",
            "deadline_type",
            "due_date",
            "description",
            "is_completed",
            "created_at",
        ],
        "search_fields": ["title", "deadline_type", "description"],
        "editable_fields": {
            "title": str,
            "deadline_type": str,
            "due_date": date,
            "description": str,
            "is_completed": bool,
        },
        "user_col": "user_id",
    },
}


def _serialize_value(value: Any) -> Any:
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    return value


def _serialize_row(obj: Any, columns: List[str]) -> Dict[str, Any]:
    return {col: _serialize_value(getattr(obj, col, None)) for col in columns}


def _redact_db_url(url: str) -> str:
    if url.startswith("sqlite"):
        return url
    parsed = urlsplit(url)
    if parsed.password:
        host = parsed.hostname or ""
        port = f":{parsed.port}" if parsed.port else ""
        user = parsed.username or ""
        netloc = f"{user}:***@{host}{port}" if user else f"{host}{port}"
        return urlunsplit((parsed.scheme, netloc, parsed.path, parsed.query, parsed.fragment))
    return url


def _coerce_value(raw: Any, target_type: Any) -> Any:
    if raw is None or raw == "":
        return None if target_type is date else raw
    if target_type is bool:
        if isinstance(raw, bool):
            return raw
        return str(raw).strip().lower() in {"true", "1", "yes", "on"}
    if target_type is int:
        return int(raw)
    if target_type is float:
        return float(raw)
    if target_type is date:
        if isinstance(raw, date):
            return raw
        return date.fromisoformat(str(raw).strip())
    return str(raw)


def _get_table_meta(table_name: str) -> Dict[str, Any]:
    meta = TABLE_CONFIG.get(table_name)
    if not meta:
        raise HTTPException(
            status_code=404,
            detail=f"Unknown table '{table_name}'. Valid tables: {', '.join(TABLE_CONFIG.keys())}",
        )
    return meta


@router.post("/claim", response_model=UserOut)
def claim_owner_access(
    payload: OwnerClaimRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Promote the signed-in user to owner using the server-configured OWNER_SETUP_KEY."""
    if not settings.OWNER_SETUP_KEY:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="OWNER_SETUP_KEY is not configured on the server. Set OWNER_EMAILS or OWNER_SETUP_KEY in environment variables.",
        )
    if not hmac.compare_digest(payload.setup_key.strip(), settings.OWNER_SETUP_KEY):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid owner setup key")

    if current_user.role != "owner":
        current_user.role = "owner"
        db.commit()
        db.refresh(current_user)
    return current_user


@router.get("/overview")
def get_owner_overview(
    db: Session = Depends(get_db),
    owner: User = Depends(get_current_owner),
):
    """Platform-wide telemetry, record totals across all users, and developer diagnostics."""
    total_minutes = db.query(func.coalesce(func.sum(StudyLog.duration_minutes), 0)).scalar() or 0
    recent_logs = db.query(StudyLog).order_by(StudyLog.created_at.desc()).limit(12).all()
    user_map = {u.id: u for u in db.query(User).all()}
    subject_map = {s.id: s for s in db.query(Subject).all()}

    sqlite_size_bytes: Optional[int] = None
    if settings.DATABASE_URL.startswith("sqlite:///"):
        db_rel = settings.DATABASE_URL.replace("sqlite:///", "", 1)
        db_path = Path(db_rel)
        if not db_path.is_absolute():
            db_path = Path(__file__).resolve().parents[2] / db_rel
        if db_path.exists():
            sqlite_size_bytes = db_path.stat().st_size

    return {
        "counts": {
            "users": db.query(User).count(),
            "owners": db.query(User).filter(User.role == "owner").count(),
            "subjects": db.query(Subject).count(),
            "modules": db.query(Module).count(),
            "topics": db.query(Topic).count(),
            "completed_topics": db.query(Topic).filter(Topic.is_completed == True).count(),  # noqa: E712
            "study_logs": db.query(StudyLog).count(),
            "total_study_hours": round(total_minutes / 60.0, 2),
            "planner_tasks": db.query(PlannerTask).count(),
            "deadlines": db.query(Deadline).count(),
        },
        "system": {
            "owner_email": owner.email,
            "database_dialect": engine.dialect.name,
            "database_target": _redact_db_url(settings.DATABASE_URL),
            "sqlite_size_bytes": sqlite_size_bytes,
            "owner_emails_configured": len(settings.OWNER_EMAILS),
            "owner_setup_key_configured": bool(settings.OWNER_SETUP_KEY),
            "api_docs_path": "/docs",
            "redoc_path": "/redoc",
            "openapi_path": "/openapi.json",
            "workspace_path": str(Path(__file__).resolve().parents[3]),
        },
        "recent_logs": [
            {
                "id": log.id,
                "user_id": log.user_id,
                "user_name": user_map[log.user_id].name if log.user_id in user_map else f"User #{log.user_id}",
                "user_email": user_map[log.user_id].email if log.user_id in user_map else "",
                "subject_code": subject_map[log.subject_id].code if log.subject_id in subject_map else "",
                "subject_name": subject_map[log.subject_id].name if log.subject_id in subject_map else "",
                "study_date": log.study_date.isoformat(),
                "duration_minutes": log.duration_minutes,
                "status": log.status,
                "notes": log.notes,
            }
            for log in recent_logs
        ],
    }


@router.get("/users")
def list_all_users(
    db: Session = Depends(get_db),
    owner: User = Depends(get_current_owner),
):
    """List every user account along with their study and syllabus counts."""
    users = db.query(User).order_by(User.id.asc()).all()
    results = []
    for u in users:
        subject_count = db.query(Subject).filter(Subject.user_id == u.id).count()
        topic_count = (
            db.query(Topic).join(Subject, Topic.subject_id == Subject.id).filter(Subject.user_id == u.id).count()
        )
        completed_topics = (
            db.query(Topic)
            .join(Subject, Topic.subject_id == Subject.id)
            .filter(Subject.user_id == u.id, Topic.is_completed == True)  # noqa: E712
            .count()
        )
        log_count = db.query(StudyLog).filter(StudyLog.user_id == u.id).count()
        minutes = (
            db.query(func.coalesce(func.sum(StudyLog.duration_minutes), 0))
            .filter(StudyLog.user_id == u.id)
            .scalar()
            or 0
        )
        task_count = db.query(PlannerTask).filter(PlannerTask.user_id == u.id).count()
        deadline_count = db.query(Deadline).filter(Deadline.user_id == u.id).count()

        results.append(
            {
                "id": u.id,
                "name": u.name,
                "email": u.email,
                "role": u.role,
                "is_owner": u.is_owner,
                "college": u.college,
                "branch": u.branch,
                "semester": u.semester,
                "daily_target_hours": u.daily_target_hours,
                "created_at": u.created_at.isoformat(),
                "subject_count": subject_count,
                "topic_count": topic_count,
                "completed_topics": completed_topics,
                "study_log_count": log_count,
                "total_study_hours": round(minutes / 60.0, 2),
                "planner_task_count": task_count,
                "deadline_count": deadline_count,
            }
        )
    return {"users": results}


@router.get("/users/{user_id}/data")
def inspect_user_data(
    user_id: int,
    db: Session = Depends(get_db),
    owner: User = Depends(get_current_owner),
):
    """Return every subject, module, topic, study log, planner task, and deadline for a user."""
    target = db.query(User).filter(User.id == user_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="User not found")

    subjects = db.query(Subject).filter(Subject.user_id == user_id).order_by(Subject.id.asc()).all()
    logs = db.query(StudyLog).filter(StudyLog.user_id == user_id).order_by(StudyLog.study_date.desc()).all()
    tasks = db.query(PlannerTask).filter(PlannerTask.user_id == user_id).order_by(PlannerTask.scheduled_date.desc()).all()
    deadlines = db.query(Deadline).filter(Deadline.user_id == user_id).order_by(Deadline.due_date.asc()).all()

    return {
        "user": _serialize_row(target, TABLE_CONFIG["users"]["columns"]),
        "subjects": [
            {
                **_serialize_row(s, TABLE_CONFIG["subjects"]["columns"]),
                "modules": [
                    {
                        **_serialize_row(m, TABLE_CONFIG["modules"]["columns"]),
                        "topics": [_serialize_row(t, TABLE_CONFIG["topics"]["columns"]) for t in m.topics],
                    }
                    for m in s.modules
                ],
            }
            for s in subjects
        ],
        "study_logs": [_serialize_row(log, TABLE_CONFIG["study_logs"]["columns"]) for log in logs],
        "planner_tasks": [_serialize_row(t, TABLE_CONFIG["planner_tasks"]["columns"]) for t in tasks],
        "deadlines": [_serialize_row(d, TABLE_CONFIG["deadlines"]["columns"]) for d in deadlines],
    }


@router.patch("/users/{user_id}")
def update_user_as_owner(
    user_id: int,
    payload: OwnerUserUpdate,
    db: Session = Depends(get_db),
    owner: User = Depends(get_current_owner),
):
    """Update a user's profile, role (owner/student), or reset their password."""
    target = db.query(User).filter(User.id == user_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="User not found")

    updates = payload.model_dump(exclude_unset=True)
    if "role" in updates and updates["role"] != "owner" and target.role == "owner":
        owner_count = db.query(User).filter(User.role == "owner").count()
        if owner_count <= 1:
            raise HTTPException(status_code=400, detail="Cannot demote the only remaining owner account")

    new_password = updates.pop("new_password", None)
    for field, value in updates.items():
        setattr(target, field, value)
    if new_password:
        target.password_hash = hash_password(new_password)

    db.commit()
    db.refresh(target)
    return _serialize_row(target, TABLE_CONFIG["users"]["columns"])


@router.delete("/users/{user_id}")
def delete_user_as_owner(
    user_id: int,
    db: Session = Depends(get_db),
    owner: User = Depends(get_current_owner),
):
    """Delete a non-self user account and all of its cascaded data."""
    if user_id == owner.id:
        raise HTTPException(status_code=400, detail="Cannot delete your currently signed-in owner account")
    target = db.query(User).filter(User.id == user_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="User not found")
    db.delete(target)
    db.commit()
    return {"deleted": True, "user_id": user_id}


@router.get("/tables/{table_name}")
def list_table_rows(
    table_name: str,
    search: Optional[str] = Query(default=None),
    user_id: Optional[int] = Query(default=None),
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    owner: User = Depends(get_current_owner),
):
    """Inspect rows in any database table with optional search and user filter."""
    meta = _get_table_meta(table_name)
    model = meta["model"]
    query = db.query(model)

    if user_id is not None:
        if meta["user_col"]:
            query = query.filter(getattr(model, meta["user_col"]) == user_id)
        elif table_name in {"modules", "topics"}:
            query = query.join(Subject, model.subject_id == Subject.id).filter(Subject.user_id == user_id)

    if search and search.strip():
        pattern = f"%{search.strip()}%"
        conditions = [getattr(model, col).ilike(pattern) for col in meta["search_fields"]]
        query = query.filter(or_(*conditions))

    total = query.count()
    rows = query.order_by(model.id.desc()).offset(offset).limit(limit).all()

    return {
        "table": table_name,
        "columns": meta["columns"],
        "editable_fields": list(meta["editable_fields"].keys()),
        "total": total,
        "rows": [_serialize_row(r, meta["columns"]) for r in rows],
    }


@router.patch("/tables/{table_name}/{row_id}")
def update_table_row(
    table_name: str,
    row_id: int,
    payload: Dict[str, Any],
    db: Session = Depends(get_db),
    owner: User = Depends(get_current_owner),
):
    """Edit safe fields of any record in any table as owner."""
    meta = _get_table_meta(table_name)
    model = meta["model"]
    row = db.query(model).filter(model.id == row_id).first()
    if not row:
        raise HTTPException(status_code=404, detail=f"Row #{row_id} not found in {table_name}")

    editable = meta["editable_fields"]
    if not payload:
        raise HTTPException(status_code=400, detail="No fields provided to update")

    for field, raw_val in payload.items():
        if field not in editable:
            raise HTTPException(status_code=400, detail=f"Field '{field}' is not editable on {table_name}")
        try:
            coerced = _coerce_value(raw_val, editable[field])
        except (ValueError, TypeError) as exc:
            raise HTTPException(status_code=400, detail=f"Invalid value for '{field}': {exc}")

        if table_name == "users" and field == "role":
            if coerced not in {"student", "owner"}:
                raise HTTPException(status_code=400, detail="Role must be 'student' or 'owner'")
            if row.role == "owner" and coerced != "owner":
                if db.query(User).filter(User.role == "owner").count() <= 1:
                    raise HTTPException(status_code=400, detail="Cannot demote the only remaining owner account")

        setattr(row, field, coerced)

    if table_name == "topics":
        if "is_completed" in payload:
            row.status = "completed" if row.is_completed else "not_started"
            row.completed_at = datetime.utcnow() if row.is_completed else None
        elif "status" in payload:
            row.is_completed = row.status == "completed"
            row.completed_at = datetime.utcnow() if row.is_completed else None

    db.commit()
    db.refresh(row)
    return _serialize_row(row, meta["columns"])


@router.delete("/tables/{table_name}/{row_id}")
def delete_table_row(
    table_name: str,
    row_id: int,
    db: Session = Depends(get_db),
    owner: User = Depends(get_current_owner),
):
    """Delete a record from any database table as owner."""
    meta = _get_table_meta(table_name)
    model = meta["model"]
    row = db.query(model).filter(model.id == row_id).first()
    if not row:
        raise HTTPException(status_code=404, detail=f"Row #{row_id} not found in {table_name}")
    if table_name == "users" and row_id == owner.id:
        raise HTTPException(status_code=400, detail="Cannot delete your currently signed-in owner account")

    db.delete(row)
    db.commit()
    return {"deleted": True, "table": table_name, "row_id": row_id}


@router.get("/export-json")
def export_full_database_json(
    db: Session = Depends(get_db),
    owner: User = Depends(get_current_owner),
):
    """Export all tables (excluding password hashes) as a downloadable JSON backup."""
    snapshot: Dict[str, Any] = {
        "exported_at": datetime.utcnow().isoformat() + "Z",
        "exported_by": owner.email,
        "tables": {},
    }
    for table_name, meta in TABLE_CONFIG.items():
        rows = db.query(meta["model"]).order_by(meta["model"].id.asc()).all()
        snapshot["tables"][table_name] = [_serialize_row(r, meta["columns"]) for r in rows]

    filename = f"studytrack_owner_backup_{date.today().isoformat()}.json"
    return Response(
        content=json.dumps(snapshot, indent=2),
        media_type="application/json",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
