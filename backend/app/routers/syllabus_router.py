from datetime import datetime
from typing import Dict, List

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session, joinedload

from app.auth import get_current_user
from app.database import get_db
from app.models import Module, StudyLog, Subject, Topic, User
from app.pdf_parser import parse_syllabus_pdf
from app.schemas import (
    ModuleCreate,
    ModuleOut,
    ParsedSyllabusImport,
    SubjectCreate,
    SubjectDetailOut,
    SubjectSummaryOut,
    SubjectUpdate,
    TopicCreate,
    TopicOut,
    TopicUpdate,
)
from app.seed_data import VTU_SEM3_SYLLABUS, import_syllabus_payload
from app.services import serialize_subject_detail, serialize_subject_summary

router = APIRouter(prefix="/api", tags=["Syllabus & Subjects"])


def _study_minutes_map(db: Session, user_id: int) -> Dict[int, int]:
    logs = db.query(StudyLog.subject_id, StudyLog.duration_minutes).filter(StudyLog.user_id == user_id).all()
    mins: Dict[int, int] = {}
    for sid, dur in logs:
        mins[sid] = mins.get(sid, 0) + dur
    return mins


@router.get("/subjects", response_model=List[SubjectSummaryOut])
def list_subjects(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    subjects = (
        db.query(Subject)
        .options(joinedload(Subject.modules).joinedload(Module.topics))
        .filter(Subject.user_id == current_user.id)
        .order_by(Subject.id.asc())
        .all()
    )
    mins_map = _study_minutes_map(db, current_user.id)
    return [serialize_subject_summary(s, mins_map) for s in subjects]


@router.get("/subjects/{subject_id}", response_model=SubjectDetailOut)
def get_subject(
    subject_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    subj = (
        db.query(Subject)
        .options(joinedload(Subject.modules).joinedload(Module.topics))
        .filter(Subject.id == subject_id, Subject.user_id == current_user.id)
        .first()
    )
    if not subj:
        raise HTTPException(status_code=404, detail="Subject not found")
    mins_map = _study_minutes_map(db, current_user.id)
    return serialize_subject_detail(subj, mins_map)


@router.post("/subjects", response_model=SubjectDetailOut, status_code=status.HTTP_201_CREATED)
def create_subject(
    payload: SubjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    modules_payload = payload.modules or [
        {"number": i, "title": f"Module {i}", "module_type": "module", "target_hours": 8, "topics": []}
        for i in range(1, 6)
    ]
    created = import_syllabus_payload(
        db,
        current_user.id,
        [
            {
                "code": payload.code.strip().upper(),
                "name": payload.name.strip(),
                "subject_type": payload.subject_type,
                "credits": payload.credits,
                "semester": payload.semester,
                "scheme": payload.scheme,
                "color": payload.color,
                "exam_date": payload.exam_date,
                "modules": modules_payload,
            }
        ],
    )
    db.commit()
    subj = (
        db.query(Subject)
        .options(joinedload(Subject.modules).joinedload(Module.topics))
        .filter(Subject.id == created[0].id)
        .first()
    )
    return serialize_subject_detail(subj, {})


@router.put("/subjects/{subject_id}", response_model=SubjectDetailOut)
def update_subject(
    subject_id: int,
    payload: SubjectUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    subj = (
        db.query(Subject)
        .options(joinedload(Subject.modules).joinedload(Module.topics))
        .filter(Subject.id == subject_id, Subject.user_id == current_user.id)
        .first()
    )
    if not subj:
        raise HTTPException(status_code=404, detail="Subject not found")
    for field, val in payload.model_dump(exclude_unset=True).items():
        setattr(subj, field, val)
    db.commit()
    db.refresh(subj)
    mins_map = _study_minutes_map(db, current_user.id)
    return serialize_subject_detail(subj, mins_map)


@router.delete("/subjects/{subject_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_subject(
    subject_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    subj = db.query(Subject).filter(Subject.id == subject_id, Subject.user_id == current_user.id).first()
    if not subj:
        raise HTTPException(status_code=404, detail="Subject not found")
    db.delete(subj)
    db.commit()


@router.post("/modules", response_model=ModuleOut, status_code=status.HTTP_201_CREATED)
def create_module(
    payload: ModuleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    subj = db.query(Subject).filter(Subject.id == payload.subject_id, Subject.user_id == current_user.id).first()
    if not subj:
        raise HTTPException(status_code=404, detail="Subject not found")
    mod = Module(
        subject_id=subj.id,
        number=payload.number,
        title=payload.title.strip(),
        module_type=payload.module_type,
        target_hours=payload.target_hours,
        order_index=payload.order_index,
    )
    db.add(mod)
    db.commit()
    db.refresh(mod)
    return {
        "id": mod.id,
        "subject_id": mod.subject_id,
        "number": mod.number,
        "title": mod.title,
        "module_type": mod.module_type,
        "target_hours": mod.target_hours,
        "order_index": mod.order_index,
        "topics": [],
        "total_topics": 0,
        "completed_topics": 0,
        "progress_percentage": 0.0,
    }


@router.post("/topics", response_model=TopicOut, status_code=status.HTTP_201_CREATED)
def create_topic(
    payload: TopicCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    mod = (
        db.query(Module)
        .join(Subject)
        .filter(Module.id == payload.module_id, Subject.user_id == current_user.id)
        .first()
    )
    if not mod:
        raise HTTPException(status_code=404, detail="Module not found")
    is_comp = payload.status == "completed"
    topic = Topic(
        module_id=mod.id,
        subject_id=mod.subject_id,
        title=payload.title.strip(),
        description=payload.description,
        difficulty=payload.difficulty,
        status=payload.status,
        is_completed=is_comp,
        estimated_hours=payload.estimated_hours,
        revision_status=payload.revision_status,
        notes=payload.notes,
        order_index=payload.order_index,
        completed_at=datetime.utcnow() if is_comp else None,
    )
    db.add(topic)
    db.commit()
    db.refresh(topic)
    return topic


@router.put("/topics/{topic_id}", response_model=TopicOut)
def update_topic(
    topic_id: int,
    payload: TopicUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    topic = (
        db.query(Topic)
        .join(Subject)
        .filter(Topic.id == topic_id, Subject.user_id == current_user.id)
        .first()
    )
    if not topic:
        raise HTTPException(status_code=404, detail="Topic not found")

    data = payload.model_dump(exclude_unset=True)
    # Keep status and is_completed synchronized
    if "is_completed" in data and "status" not in data:
        data["status"] = "completed" if data["is_completed"] else "not_started"
    elif "status" in data:
        data["is_completed"] = data["status"] == "completed"

    for field, val in data.items():
        setattr(topic, field, val)

    if topic.is_completed and not topic.completed_at:
        topic.completed_at = datetime.utcnow()
    elif not topic.is_completed:
        topic.completed_at = None

    db.commit()
    db.refresh(topic)
    return topic


@router.delete("/topics/{topic_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_topic(
    topic_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    topic = (
        db.query(Topic)
        .join(Subject)
        .filter(Topic.id == topic_id, Subject.user_id == current_user.id)
        .first()
    )
    if not topic:
        raise HTTPException(status_code=404, detail="Topic not found")
    db.delete(topic)
    db.commit()


@router.post("/syllabus/upload-pdf")
async def upload_and_parse_pdf(
    file: UploadFile = File(...),
    auto_import: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Extract subjects, modules, topics, and practicals from an uploaded PDF."""
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Please upload a valid .pdf file")

    pdf_bytes = await file.read()
    if not pdf_bytes:
        raise HTTPException(status_code=400, detail="Uploaded PDF is empty")

    parsed = parse_syllabus_pdf(pdf_bytes, filename=file.filename)
    if auto_import and parsed["subjects"]:
        created = import_syllabus_payload(db, current_user.id, parsed["subjects"], mark_sample_progress=False)
        db.commit()
        parsed["imported_subject_ids"] = [s.id for s in created]

    return parsed


@router.post("/syllabus/import")
def import_parsed_syllabus(
    payload: ParsedSyllabusImport,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Save reviewed/edited subjects extracted from PDF into the database."""
    if not payload.subjects:
        raise HTTPException(status_code=400, detail="No subjects provided to import")
    created = import_syllabus_payload(db, current_user.id, payload.subjects, mark_sample_progress=False)
    db.commit()
    return {"imported_count": len(created), "subject_ids": [s.id for s in created]}


@router.post("/syllabus/load-sample")
def load_sample_vtu_syllabus(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Load the VTU 2025 Scheme Semester 3 CSE sample syllabus for the current user."""
    existing_codes = {
        row[0] for row in db.query(Subject.code).filter(Subject.user_id == current_user.id).all()
    }
    to_import = [s for s in VTU_SEM3_SYLLABUS if s["code"] not in existing_codes]
    if not to_import:
        return {"imported_count": 0, "message": "Sample VTU Semester 3 subjects are already loaded."}
    created = import_syllabus_payload(db, current_user.id, to_import, mark_sample_progress=False)
    db.commit()
    return {"imported_count": len(created), "message": f"Loaded {len(created)} VTU Semester 3 subjects."}
