from datetime import date, datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload

from app.auth import get_current_user
from app.database import get_db
from app.models import Deadline, PlannerTask, Subject, Topic, User
from app.schemas import (
    DeadlineCreate,
    DeadlineOut,
    DeadlineUpdate,
    GeneratePlanRequest,
    PlannerTaskCreate,
    PlannerTaskOut,
    PlannerTaskUpdate,
    RescheduleRequest,
)

router = APIRouter(prefix="/api", tags=["Smart Study Planner & Deadlines"])


def _serialize_task(task: PlannerTask) -> dict:
    return {
        "id": task.id,
        "subject_id": task.subject_id,
        "subject_code": task.subject.code if task.subject else None,
        "subject_name": task.subject.name if task.subject else None,
        "subject_color": task.subject.color if task.subject else "#6366f1",
        "topic_id": task.topic_id,
        "topic_title": task.topic.title if task.topic else None,
        "title": task.title,
        "task_type": task.task_type,
        "scheduled_date": task.scheduled_date,
        "due_date": task.due_date,
        "priority": task.priority,
        "estimated_minutes": task.estimated_minutes,
        "is_completed": task.is_completed,
        "notes": task.notes or "",
    }


def _serialize_deadline(dl: Deadline, today: date) -> dict:
    return {
        "id": dl.id,
        "subject_id": dl.subject_id,
        "subject_code": dl.subject.code if dl.subject else None,
        "subject_name": dl.subject.name if dl.subject else None,
        "subject_color": dl.subject.color if dl.subject else "#6366f1",
        "title": dl.title,
        "deadline_type": dl.deadline_type,
        "due_date": dl.due_date,
        "description": dl.description or "",
        "is_completed": dl.is_completed,
        "days_remaining": (dl.due_date - today).days,
    }


@router.get("/planner/tasks", response_model=List[PlannerTaskOut])
def list_planner_tasks(
    target_date: Optional[date] = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = (
        db.query(PlannerTask)
        .options(joinedload(PlannerTask.subject), joinedload(PlannerTask.topic))
        .filter(PlannerTask.user_id == current_user.id)
    )
    if target_date:
        q = q.filter(PlannerTask.scheduled_date == target_date)
    tasks = q.order_by(PlannerTask.scheduled_date.asc(), PlannerTask.is_completed.asc(), PlannerTask.id.asc()).all()
    return [_serialize_task(t) for t in tasks]


@router.post("/planner/tasks", response_model=PlannerTaskOut, status_code=status.HTTP_201_CREATED)
def create_planner_task(
    payload: PlannerTaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = PlannerTask(
        user_id=current_user.id,
        subject_id=payload.subject_id,
        topic_id=payload.topic_id,
        title=payload.title.strip(),
        task_type=payload.task_type,
        scheduled_date=payload.scheduled_date,
        due_date=payload.due_date,
        priority=payload.priority,
        estimated_minutes=payload.estimated_minutes,
        notes=payload.notes,
    )
    db.add(task)
    db.commit()
    task = (
        db.query(PlannerTask)
        .options(joinedload(PlannerTask.subject), joinedload(PlannerTask.topic))
        .filter(PlannerTask.id == task.id)
        .first()
    )
    return _serialize_task(task)


@router.put("/planner/tasks/{task_id}", response_model=PlannerTaskOut)
def update_planner_task(
    task_id: int,
    payload: PlannerTaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = db.query(PlannerTask).filter(PlannerTask.id == task_id, PlannerTask.user_id == current_user.id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    for field, val in payload.model_dump(exclude_unset=True).items():
        setattr(task, field, val)

    # Optionally sync linked topic completion when task is marked completed
    if payload.is_completed is True and task.topic_id:
        topic = db.query(Topic).filter(Topic.id == task.topic_id).first()
        if topic and not topic.is_completed:
            topic.is_completed = True
            topic.status = "completed"
            topic.completed_at = datetime.utcnow()

    db.commit()
    task = (
        db.query(PlannerTask)
        .options(joinedload(PlannerTask.subject), joinedload(PlannerTask.topic))
        .filter(PlannerTask.id == task.id)
        .first()
    )
    return _serialize_task(task)


@router.delete("/planner/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_planner_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = db.query(PlannerTask).filter(PlannerTask.id == task_id, PlannerTask.user_id == current_user.id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    db.delete(task)
    db.commit()


@router.post("/planner/generate", response_model=List[PlannerTaskOut])
def generate_smart_plan(
    payload: GeneratePlanRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Generate a prioritized daily study plan from incomplete syllabus topics,
    weighing topic difficulty, in-progress momentum, and upcoming exam deadlines.
    """
    target_hours = payload.target_hours or current_user.daily_target_hours or 3.0
    budget_minutes = int(target_hours * 60)

    if payload.replace_existing_unfinished:
        db.query(PlannerTask).filter(
            PlannerTask.user_id == current_user.id,
            PlannerTask.scheduled_date == payload.target_date,
            PlannerTask.is_completed == False,  # noqa: E712
        ).delete()

    existing_topic_ids = {
        row[0]
        for row in db.query(PlannerTask.topic_id)
        .filter(
            PlannerTask.user_id == current_user.id,
            PlannerTask.scheduled_date == payload.target_date,
            PlannerTask.topic_id.isnot(None),
        )
        .all()
    }

    deadlines = (
        db.query(Deadline)
        .filter(Deadline.user_id == current_user.id, Deadline.is_completed == False)  # noqa: E712
        .all()
    )
    nearest_deadline_by_subj = {}
    for dl in deadlines:
        if dl.subject_id:
            days_left = max(0, (dl.due_date - payload.target_date).days)
            if dl.subject_id not in nearest_deadline_by_subj or days_left < nearest_deadline_by_subj[dl.subject_id]:
                nearest_deadline_by_subj[dl.subject_id] = days_left

    subjects = (
        db.query(Subject)
        .options(joinedload(Subject.topics))
        .filter(Subject.user_id == current_user.id)
        .all()
    )

    candidates = []
    diff_score = {"hard": 30, "medium": 18, "easy": 10}
    for subj in subjects:
        urgency = 0
        dl_days = nearest_deadline_by_subj.get(subj.id)
        if dl_days is not None:
            urgency = max(0, 40 - dl_days)
        elif subj.exam_date:
            ex_days = max(0, (subj.exam_date - payload.target_date).days)
            urgency = max(0, 35 - ex_days)

        for topic in subj.topics:
            if topic.is_completed or topic.id in existing_topic_ids:
                continue
            score = diff_score.get(topic.difficulty, 15) + urgency
            if topic.status == "in_progress":
                score += 12
            if topic.revision_status == "needs_revision":
                score += 15
            candidates.append((score, subj, topic))

    candidates.sort(key=lambda item: item[0], reverse=True)

    # Spread across subjects so a single day isn't monotonous unless urgent
    used_minutes = 0
    created_ids = []
    subj_counts = {}
    for score, subj, topic in candidates:
        if used_minutes >= budget_minutes or len(created_ids) >= 6:
            break
        if subj_counts.get(subj.id, 0) >= 2 and len(subjects) > 2:
            continue
        est_mins = min(90, max(30, int(topic.estimated_hours * 45)))
        if used_minutes + est_mins > budget_minutes + 30 and created_ids:
            continue

        prio = "high" if (topic.difficulty == "hard" or score >= 45) else ("medium" if score >= 25 else "low")
        task_type = "revision" if topic.revision_status == "needs_revision" else "study"
        task = PlannerTask(
            user_id=current_user.id,
            subject_id=subj.id,
            topic_id=topic.id,
            title=topic.title,
            task_type=task_type,
            scheduled_date=payload.target_date,
            due_date=subj.exam_date,
            priority=prio,
            estimated_minutes=est_mins,
            notes=f"Auto-planned ({topic.difficulty.title()} priority · {subj.code})",
        )
        db.add(task)
        db.flush()
        created_ids.append(task.id)
        used_minutes += est_mins
        subj_counts[subj.id] = subj_counts.get(subj.id, 0) + 1

    db.commit()
    tasks = (
        db.query(PlannerTask)
        .options(joinedload(PlannerTask.subject), joinedload(PlannerTask.topic))
        .filter(PlannerTask.user_id == current_user.id, PlannerTask.scheduled_date == payload.target_date)
        .order_by(PlannerTask.is_completed.asc(), PlannerTask.id.asc())
        .all()
    )
    return [_serialize_task(t) for t in tasks]


@router.post("/planner/reschedule-unfinished")
def reschedule_unfinished(
    payload: RescheduleRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Move all unfinished tasks from before `from_before_date` to `to_date`."""
    unfinished = (
        db.query(PlannerTask)
        .filter(
            PlannerTask.user_id == current_user.id,
            PlannerTask.is_completed == False,  # noqa: E712
            PlannerTask.scheduled_date < payload.from_before_date,
        )
        .all()
    )
    for task in unfinished:
        task.scheduled_date = payload.to_date
    db.commit()
    return {"rescheduled_count": len(unfinished), "to_date": payload.to_date}


# ---------- Deadlines & Exams ----------
@router.get("/deadlines", response_model=List[DeadlineOut])
def list_deadlines(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    today = date.today()
    dls = (
        db.query(Deadline)
        .options(joinedload(Deadline.subject))
        .filter(Deadline.user_id == current_user.id)
        .order_by(Deadline.is_completed.asc(), Deadline.due_date.asc())
        .all()
    )
    return [_serialize_deadline(d, today) for d in dls]


@router.post("/deadlines", response_model=DeadlineOut, status_code=status.HTTP_201_CREATED)
def create_deadline(
    payload: DeadlineCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    dl = Deadline(
        user_id=current_user.id,
        subject_id=payload.subject_id,
        title=payload.title.strip(),
        deadline_type=payload.deadline_type,
        due_date=payload.due_date,
        description=payload.description,
    )
    db.add(dl)
    db.commit()
    dl = (
        db.query(Deadline)
        .options(joinedload(Deadline.subject))
        .filter(Deadline.id == dl.id)
        .first()
    )
    return _serialize_deadline(dl, date.today())


@router.put("/deadlines/{deadline_id}", response_model=DeadlineOut)
def update_deadline(
    deadline_id: int,
    payload: DeadlineUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    dl = db.query(Deadline).filter(Deadline.id == deadline_id, Deadline.user_id == current_user.id).first()
    if not dl:
        raise HTTPException(status_code=404, detail="Deadline not found")
    for field, val in payload.model_dump(exclude_unset=True).items():
        setattr(dl, field, val)
    db.commit()
    dl = (
        db.query(Deadline)
        .options(joinedload(Deadline.subject))
        .filter(Deadline.id == dl.id)
        .first()
    )
    return _serialize_deadline(dl, date.today())


@router.delete("/deadlines/{deadline_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_deadline(
    deadline_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    dl = db.query(Deadline).filter(Deadline.id == deadline_id, Deadline.user_id == current_user.id).first()
    if not dl:
        raise HTTPException(status_code=404, detail="Deadline not found")
    db.delete(dl)
    db.commit()
