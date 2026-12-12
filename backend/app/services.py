from datetime import date, timedelta
from typing import Dict, List, Tuple

from sqlalchemy.orm import Session, joinedload

from app.models import Deadline, Module, StudyLog, Subject, Topic, User


def compute_streaks(study_dates: List[date], today: date) -> Tuple[int, int]:
    """Return (current_streak, longest_streak) in consecutive days."""
    if not study_dates:
        return 0, 0
    unique_days = sorted(set(study_dates))
    day_set = set(unique_days)

    # Current streak: consecutive days ending today or yesterday
    current = 0
    cursor = today if today in day_set else (today - timedelta(days=1) if (today - timedelta(days=1)) in day_set else None)
    while cursor and cursor in day_set:
        current += 1
        cursor = cursor - timedelta(days=1)

    # Longest streak across all history
    longest = 0
    run = 0
    prev = None
    for d in unique_days:
        if prev and (d - prev).days == 1:
            run += 1
        else:
            run = 1
        longest = max(longest, run)
        prev = d

    return current, longest


def serialize_subject_summary(subject: Subject, study_minutes_by_subj: Dict[int, int]) -> dict:
    """Compute progress metrics for a subject."""
    topics = subject.topics or []
    total = len(topics)
    completed = sum(1 for t in topics if t.is_completed or t.status == "completed")
    in_progress = sum(1 for t in topics if not (t.is_completed or t.status == "completed") and t.status == "in_progress")
    pending = max(0, total - completed)
    pct = round((completed / total) * 100, 1) if total > 0 else 0.0
    hours = round(study_minutes_by_subj.get(subject.id, 0) / 60.0, 2)

    return {
        "id": subject.id,
        "code": subject.code,
        "name": subject.name,
        "subject_type": subject.subject_type,
        "credits": subject.credits,
        "semester": subject.semester,
        "scheme": subject.scheme,
        "cie_marks": subject.cie_marks,
        "see_marks": subject.see_marks,
        "color": subject.color,
        "personal_notes": subject.personal_notes or "",
        "revision_status": subject.revision_status or "not_started",
        "exam_date": subject.exam_date,
        "total_topics": total,
        "completed_topics": completed,
        "in_progress_topics": in_progress,
        "pending_topics": pending,
        "progress_percentage": pct,
        "study_hours": hours,
        "module_count": len(subject.modules or []),
    }


def serialize_subject_detail(subject: Subject, study_minutes_by_subj: Dict[int, int]) -> dict:
    """Serialize subject with full module-wise breakdown and topics."""
    base = serialize_subject_summary(subject, study_minutes_by_subj)
    modules_out = []
    for mod in sorted(subject.modules, key=lambda m: m.order_index):
        mod_topics = sorted(mod.topics, key=lambda t: t.order_index)
        total = len(mod_topics)
        comp = sum(1 for t in mod_topics if t.is_completed or t.status == "completed")
        pct = round((comp / total) * 100, 1) if total > 0 else 0.0
        modules_out.append(
            {
                "id": mod.id,
                "subject_id": mod.subject_id,
                "number": mod.number,
                "title": mod.title,
                "module_type": mod.module_type,
                "target_hours": mod.target_hours,
                "order_index": mod.order_index,
                "total_topics": total,
                "completed_topics": comp,
                "progress_percentage": pct,
                "topics": [
                    {
                        "id": t.id,
                        "module_id": t.module_id,
                        "subject_id": t.subject_id,
                        "title": t.title,
                        "description": t.description or "",
                        "difficulty": t.difficulty,
                        "status": t.status,
                        "is_completed": t.is_completed,
                        "estimated_hours": t.estimated_hours,
                        "revision_status": t.revision_status,
                        "notes": t.notes or "",
                        "order_index": t.order_index,
                        "completed_at": t.completed_at,
                    }
                    for t in mod_topics
                ],
            }
        )
    base["modules"] = modules_out
    return base


def build_dashboard_and_analytics(db: Session, user: User) -> dict:
    """Aggregate dashboard KPIs, weekly charts, subject comparisons, and notifications."""
    today = date.today()
    subjects = (
        db.query(Subject)
        .options(joinedload(Subject.modules).joinedload(Module.topics))
        .filter(Subject.user_id == user.id)
        .order_by(Subject.id.asc())
        .all()
    )
    logs = (
        db.query(StudyLog)
        .filter(StudyLog.user_id == user.id)
        .order_by(StudyLog.study_date.desc(), StudyLog.created_at.desc())
        .all()
    )
    deadlines = (
        db.query(Deadline)
        .filter(Deadline.user_id == user.id)
        .order_by(Deadline.due_date.asc())
        .all()
    )

    minutes_by_subj: Dict[int, int] = {}
    minutes_by_date: Dict[date, int] = {}
    sessions_by_date: Dict[date, int] = {}
    for log in logs:
        minutes_by_subj[log.subject_id] = minutes_by_subj.get(log.subject_id, 0) + log.duration_minutes
        minutes_by_date[log.study_date] = minutes_by_date.get(log.study_date, 0) + log.duration_minutes
        sessions_by_date[log.study_date] = sessions_by_date.get(log.study_date, 0) + 1

    subject_summaries = [serialize_subject_summary(s, minutes_by_subj) for s in subjects]

    total_subjects = len(subjects)
    total_topics = sum(s["total_topics"] for s in subject_summaries)
    completed_topics = sum(s["completed_topics"] for s in subject_summaries)
    in_progress_topics = sum(s["in_progress_topics"] for s in subject_summaries)
    pending_topics = max(0, total_topics - completed_topics)
    overall_completion = round((completed_topics / total_topics) * 100, 1) if total_topics > 0 else 0.0

    total_minutes = sum(log.duration_minutes for log in logs)
    total_study_hours = round(total_minutes / 60.0, 1)

    today_minutes = minutes_by_date.get(today, 0)
    today_hours = round(today_minutes / 60.0, 2)
    target_minutes = max(30, int(user.daily_target_hours * 60))
    today_progress_pct = min(100.0, round((today_minutes / target_minutes) * 100, 1))

    current_streak, longest_streak = compute_streaks([l.study_date for l in logs], today)

    # Weekly chart (last 7 days)
    weekly_activity = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        mins = minutes_by_date.get(d, 0)
        weekly_activity.append(
            {
                "date": d.isoformat(),
                "day": d.strftime("%a"),
                "hours": round(mins / 60.0, 2),
                "minutes": mins,
                "sessions": sessions_by_date.get(d, 0),
                "target": user.daily_target_hours,
            }
        )

    # 30-day trend for monthly report / heatmap
    monthly_activity = []
    for i in range(29, -1, -1):
        d = today - timedelta(days=i)
        mins = minutes_by_date.get(d, 0)
        monthly_activity.append(
            {
                "date": d.isoformat(),
                "label": d.strftime("%b %d"),
                "hours": round(mins / 60.0, 2),
                "minutes": mins,
                "sessions": sessions_by_date.get(d, 0),
            }
        )

    # Subject map for deadlines
    subj_map = {s.id: s for s in subjects}
    upcoming_deadlines = []
    for dl in deadlines:
        if dl.is_completed:
            continue
        days_rem = (dl.due_date - today).days
        subj = subj_map.get(dl.subject_id)
        upcoming_deadlines.append(
            {
                "id": dl.id,
                "subject_id": dl.subject_id,
                "subject_code": subj.code if subj else None,
                "subject_name": subj.name if subj else None,
                "subject_color": subj.color if subj else "#6366f1",
                "title": dl.title,
                "deadline_type": dl.deadline_type,
                "due_date": dl.due_date,
                "description": dl.description or "",
                "is_completed": dl.is_completed,
                "days_remaining": days_rem,
            }
        )

    # Generate smart reminders & notifications
    notifications = []
    if today_hours < user.daily_target_hours:
        remaining_mins = max(0, target_minutes - today_minutes)
        notifications.append(
            {
                "id": "daily-target",
                "type": "target",
                "severity": "info",
                "title": "Daily Study Target",
                "message": f"You've studied {today_hours}h today. Log {remaining_mins} more mins to hit your {user.daily_target_hours}h daily goal.",
            }
        )
    else:
        notifications.append(
            {
                "id": "daily-target-hit",
                "type": "target",
                "severity": "success",
                "title": "Daily Goal Achieved!",
                "message": f"Awesome consistency! You completed {today_hours}h today against your {user.daily_target_hours}h target.",
            }
        )

    for dl in upcoming_deadlines:
        if 0 <= dl["days_remaining"] <= 14:
            sev = "urgent" if dl["days_remaining"] <= 3 else "warning"
            kind = "Exam" if dl["deadline_type"] in ("exam", "ia_test", "lab_test") else "Deadline"
            when_txt = "Today!" if dl["days_remaining"] == 0 else f"in {dl['days_remaining']} day(s)"
            notifications.append(
                {
                    "id": f"dl-{dl['id']}",
                    "type": dl["deadline_type"],
                    "severity": sev,
                    "title": f"Upcoming {kind}: {dl['subject_code'] or 'General'}",
                    "message": f"{dl['title']} is due {when_txt} ({dl['due_date']}).",
                }
            )

    # Hard incomplete topics reminder
    hard_pending = []
    for s in subjects:
        for t in s.topics:
            if not t.is_completed and t.difficulty == "hard":
                hard_pending.append((s.code, t.title))
    if hard_pending:
        notifications.append(
            {
                "id": "hard-topics",
                "type": "pending",
                "severity": "warning",
                "title": f"{len(hard_pending)} High-Priority Topics Pending",
                "message": f"Next up: [{hard_pending[0][0]}] {hard_pending[0][1][:70]}",
            }
        )

    return {
        "summary": {
            "total_subjects": total_subjects,
            "total_topics": total_topics,
            "completed_topics": completed_topics,
            "in_progress_topics": in_progress_topics,
            "pending_topics": pending_topics,
            "overall_completion": overall_completion,
            "total_study_hours": total_study_hours,
            "today_minutes": today_minutes,
            "today_hours": today_hours,
            "daily_target_hours": user.daily_target_hours,
            "today_progress_percentage": today_progress_pct,
            "current_streak": current_streak,
            "longest_streak": longest_streak,
        },
        "weekly_activity": weekly_activity,
        "monthly_activity": monthly_activity,
        "subject_progress": subject_summaries,
        "upcoming_deadlines": upcoming_deadlines,
        "notifications": notifications,
    }
