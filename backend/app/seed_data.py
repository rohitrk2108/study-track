from datetime import date, datetime, timedelta
from sqlalchemy.orm import Session

from app.models import Module, Subject, Topic


def import_syllabus_payload(db: Session, user_id: int, subjects_data: list, mark_sample_progress: bool = False) -> list:
    """Persist structured subjects/modules/topics into the database for a user."""
    created_subjects = []
    today = date.today()
    for s_idx, s_data in enumerate(subjects_data):
        exam_dt = None
        if s_data.get("exam_offset_days"):
            exam_dt = today + timedelta(days=int(s_data["exam_offset_days"]))
        elif s_data.get("exam_date"):
            exam_dt = s_data["exam_date"]

        subj = Subject(
            user_id=user_id,
            code=s_data.get("code", f"SUBJ{s_idx + 1}"),
            name=s_data.get("name", "Untitled Subject"),
            subject_type=s_data.get("subject_type", "theory"),
            credits=int(s_data.get("credits", 3)),
            semester=int(s_data.get("semester", 3)),
            scheme=str(s_data.get("scheme", "2025")),
            color=s_data.get("color", "#6366f1"),
            exam_date=exam_dt,
            revision_status="not_started",
            personal_notes="",
        )
        db.add(subj)
        db.flush()

        for m_idx, m_data in enumerate(s_data.get("modules", [])):
            mod = Module(
                subject_id=subj.id,
                number=int(m_data.get("number", m_idx + 1)),
                title=m_data.get("title", f"Module {m_idx + 1}"),
                module_type=m_data.get("module_type", "module"),
                target_hours=float(m_data.get("target_hours", 8.0)),
                order_index=int(m_data.get("order_index", m_idx + 1)),
            )
            db.add(mod)
            db.flush()

            for t_idx, t_raw in enumerate(m_data.get("topics", [])):
                if isinstance(t_raw, tuple):
                    t_title, t_diff = t_raw
                    est_hrs = 1.5
                else:
                    t_title = t_raw.get("title", "Untitled Topic")
                    t_diff = t_raw.get("difficulty", "medium")
                    est_hrs = float(t_raw.get("estimated_hours", 1.5))

                topic = Topic(
                    module_id=mod.id,
                    subject_id=subj.id,
                    title=t_title,
                    difficulty=t_diff,
                    status="not_started",
                    is_completed=False,
                    estimated_hours=est_hrs,
                    revision_status="none",
                    order_index=t_idx + 1,
                    completed_at=None,
                )
                db.add(topic)

        created_subjects.append(subj)
    db.flush()
    return created_subjects
