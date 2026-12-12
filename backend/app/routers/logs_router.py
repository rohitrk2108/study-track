from datetime import date, datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload

from app.auth import get_current_user
from app.database import get_db
from app.models import Module, StudyLog, Subject, Topic, User
from app.schemas import StudyLogCreate, StudyLogOut, StudyLogUpdate

router = APIRouter(prefix="/api/logs", tags=["Daily Study Logs"])


def _serialize_log(log: StudyLog) -> dict:
    return {
        "id": log.id,
        "subject_id": log.subject_id,
        "subject_code": log.subject.code if log.subject else "",
        "subject_name": log.subject.name if log.subject else "",
        "subject_color": log.subject.color if log.subject else "#6366f1",
        "module_id": log.module_id,
        "module_title": log.module.title if log.module else None,
        "topic_id": log.topic_id,
        "topic_title": log.topic.title if log.topic else None,
        "study_date": log.study_date,
        "duration_minutes": log.duration_minutes,
        "status": log.status,
        "notes": log.notes or "",
        "achievements": log.achievements or "",
        "pending_tasks": log.pending_tasks or "",
        "created_at": log.created_at,
    }


@router.get("", response_model=List[StudyLogOut])
def list_logs(
    subject_id: Optional[int] = Query(default=None),
    start_date: Optional[date] = Query(default=None),
    end_date: Optional[date] = Query(default=None),
    limit: int = Query(default=100, le=500),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = (
        db.query(StudyLog)
        .options(joinedload(StudyLog.subject), joinedload(StudyLog.module), joinedload(StudyLog.topic))
        .filter(StudyLog.user_id == current_user.id)
    )
    if subject_id:
        q = q.filter(StudyLog.subject_id == subject_id)
    if start_date:
        q = q.filter(StudyLog.study_date >= start_date)
    if end_date:
        q = q.filter(StudyLog.study_date <= end_date)

    logs = q.order_by(StudyLog.study_date.desc(), StudyLog.created_at.desc()).limit(limit).all()
    return [_serialize_log(l) for l in logs]


@router.post("", response_model=StudyLogOut, status_code=status.HTTP_201_CREATED)
def create_log(
    payload: StudyLogCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    subj = db.query(Subject).filter(Subject.id == payload.subject_id, Subject.user_id == current_user.id).first()
    if not subj:
        raise HTTPException(status_code=404, detail="Subject not found")

    log = StudyLog(
        user_id=current_user.id,
        subject_id=subj.id,
        module_id=payload.module_id,
        topic_id=payload.topic_id,
        study_date=payload.study_date,
        duration_minutes=payload.duration_minutes,
        status=payload.status,
        notes=payload.notes,
        achievements=payload.achievements,
        pending_tasks=payload.pending_tasks,
    )
    db.add(log)

    # Automatically sync topic completion status when a log updates it
    if payload.topic_id:
        topic = db.query(Topic).filter(Topic.id == payload.topic_id, Topic.subject_id == subj.id).first()
        if topic:
            topic.status = payload.status
            topic.is_completed = payload.status == "completed"
            topic.completed_at = datetime.utcnow() if topic.is_completed else None
            if payload.notes and not topic.notes:
                topic.notes = payload.notes

    db.commit()
    db.refresh(log)
    log = (
        db.query(StudyLog)
        .options(joinedload(StudyLog.subject), joinedload(StudyLog.module), joinedload(StudyLog.topic))
        .filter(StudyLog.id == log.id)
        .first()
    )
    return _serialize_log(log)


@router.put("/{log_id}", response_model=StudyLogOut)
def update_log(
    log_id: int,
    payload: StudyLogUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    log = db.query(StudyLog).filter(StudyLog.id == log_id, StudyLog.user_id == current_user.id).first()
    if not log:
        raise HTTPException(status_code=404, detail="Study log not found")
    for field, val in payload.model_dump(exclude_unset=True).items():
        setattr(log, field, val)
    if log.topic_id and payload.status:
        topic = db.query(Topic).filter(Topic.id == log.topic_id).first()
        if topic:
            topic.status = payload.status
            topic.is_completed = payload.status == "completed"
            topic.completed_at = datetime.utcnow() if topic.is_completed else None
    db.commit()
    log = (
        db.query(StudyLog)
        .options(joinedload(StudyLog.subject), joinedload(StudyLog.module), joinedload(StudyLog.topic))
        .filter(StudyLog.id == log.id)
        .first()
    )
    return _serialize_log(log)


@router.delete("/{log_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_log(
    log_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    log = db.query(StudyLog).filter(StudyLog.id == log_id, StudyLog.user_id == current_user.id).first()
    if not log:
        raise HTTPException(status_code=404, detail="Study log not found")
    db.delete(log)
    db.commit()
