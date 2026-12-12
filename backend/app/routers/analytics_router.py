from fastapi import APIRouter, Depends
from fastapi.responses import Response
from sqlalchemy.orm import Session, joinedload

from app.auth import get_current_user
from app.database import get_db
from app.models import StudyLog, User
from app.pdf_exporter import generate_progress_report_pdf
from app.services import build_dashboard_and_analytics

router = APIRouter(prefix="/api", tags=["Dashboard, Analytics & Reports"])


@router.get("/dashboard")
def get_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return build_dashboard_and_analytics(db, current_user)


@router.get("/analytics")
def get_analytics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    data = build_dashboard_and_analytics(db, current_user)
    return data


@router.get("/notifications")
def get_notifications(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    data = build_dashboard_and_analytics(db, current_user)
    return {"notifications": data["notifications"]}


@router.get("/reports/export-pdf")
def export_pdf_report(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Generate and download a comprehensive academic progress PDF report."""
    analytics = build_dashboard_and_analytics(db, current_user)
    recent_logs_orm = (
        db.query(StudyLog)
        .options(joinedload(StudyLog.subject), joinedload(StudyLog.topic))
        .filter(StudyLog.user_id == current_user.id)
        .order_by(StudyLog.study_date.desc())
        .limit(15)
        .all()
    )
    recent_logs = [
        {
            "study_date": l.study_date,
            "subject_code": l.subject.code if l.subject else "-",
            "topic_title": l.topic.title if l.topic else "General Study",
            "duration_minutes": l.duration_minutes,
            "status": l.status,
        }
        for l in recent_logs_orm
    ]
    pdf_bytes = generate_progress_report_pdf(
        user_name=current_user.name,
        user_email=current_user.email,
        semester=current_user.semester,
        summary=analytics["summary"],
        subjects=analytics["subject_progress"],
        recent_logs=recent_logs,
        upcoming_deadlines=analytics["upcoming_deadlines"],
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="StudyTrack_Progress_Report.pdf"'},
    )
