from datetime import date, datetime
from typing import List, Optional
from pydantic import BaseModel, EmailStr, Field


# ---------- Auth & User ----------
class UserCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(..., min_length=6)
    college: str = "VTU Engineering"
    branch: str = "Computer Science & Engineering"
    semester: int = 3
    daily_target_hours: float = 3.0


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserUpdate(BaseModel):
    name: Optional[str] = None
    college: Optional[str] = None
    branch: Optional[str] = None
    semester: Optional[int] = None
    daily_target_hours: Optional[float] = Field(default=None, ge=0.5, le=16.0)


class UserOut(BaseModel):
    id: int
    name: str
    email: str
    college: str
    branch: str
    semester: int
    daily_target_hours: float
    role: str = "student"
    is_owner: bool = False
    created_at: datetime

    class Config:
        from_attributes = True


class OwnerClaimRequest(BaseModel):
    setup_key: str = Field(..., min_length=4, max_length=200)


class OwnerUserUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    college: Optional[str] = None
    branch: Optional[str] = None
    semester: Optional[int] = Field(default=None, ge=1, le=8)
    daily_target_hours: Optional[float] = Field(default=None, ge=0.5, le=16.0)
    role: Optional[str] = Field(default=None, pattern="^(student|owner)$")
    new_password: Optional[str] = Field(default=None, min_length=6, max_length=128)


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# ---------- Topics & Modules ----------
class TopicBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=400)
    description: str = ""
    difficulty: str = "medium"
    status: str = "not_started"
    estimated_hours: float = 1.0
    revision_status: str = "none"
    notes: str = ""
    order_index: int = 1


class TopicCreate(TopicBase):
    module_id: int


class TopicUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    difficulty: Optional[str] = None
    status: Optional[str] = None
    is_completed: Optional[bool] = None
    estimated_hours: Optional[float] = None
    revision_status: Optional[str] = None
    notes: Optional[str] = None
    order_index: Optional[int] = None


class TopicOut(BaseModel):
    id: int
    module_id: int
    subject_id: int
    title: str
    description: str
    difficulty: str
    status: str
    is_completed: bool
    estimated_hours: float
    revision_status: str
    notes: str
    order_index: int
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ModuleCreate(BaseModel):
    subject_id: int
    number: int = 1
    title: str
    module_type: str = "module"
    target_hours: float = 8.0
    order_index: int = 1


class ModuleOut(BaseModel):
    id: int
    subject_id: int
    number: int
    title: str
    module_type: str
    target_hours: float
    order_index: int
    topics: List[TopicOut] = []
    total_topics: int = 0
    completed_topics: int = 0
    progress_percentage: float = 0.0

    class Config:
        from_attributes = True


# ---------- Subjects ----------
class SubjectCreate(BaseModel):
    code: str = Field(..., min_length=2, max_length=40)
    name: str = Field(..., min_length=2, max_length=200)
    subject_type: str = "theory"
    credits: int = 3
    semester: int = 3
    scheme: str = "2025"
    cie_marks: int = 50
    see_marks: int = 50
    color: str = "#6366f1"
    exam_date: Optional[date] = None
    modules: Optional[List[dict]] = None


class SubjectUpdate(BaseModel):
    code: Optional[str] = None
    name: Optional[str] = None
    subject_type: Optional[str] = None
    credits: Optional[int] = None
    semester: Optional[int] = None
    color: Optional[str] = None
    personal_notes: Optional[str] = None
    revision_status: Optional[str] = None
    exam_date: Optional[date] = None


class SubjectSummaryOut(BaseModel):
    id: int
    code: str
    name: str
    subject_type: str
    credits: int
    semester: int
    scheme: str
    cie_marks: int
    see_marks: int
    color: str
    personal_notes: str
    revision_status: str
    exam_date: Optional[date] = None
    total_topics: int = 0
    completed_topics: int = 0
    in_progress_topics: int = 0
    pending_topics: int = 0
    progress_percentage: float = 0.0
    study_hours: float = 0.0
    module_count: int = 0

    class Config:
        from_attributes = True


class SubjectDetailOut(SubjectSummaryOut):
    modules: List[ModuleOut] = []


# ---------- Study Logs ----------
class StudyLogCreate(BaseModel):
    subject_id: int
    module_id: Optional[int] = None
    topic_id: Optional[int] = None
    study_date: date = Field(default_factory=date.today)
    duration_minutes: int = Field(..., ge=5, le=720)
    status: str = "in_progress"
    notes: str = ""
    achievements: str = ""
    pending_tasks: str = ""


class StudyLogUpdate(BaseModel):
    subject_id: Optional[int] = None
    module_id: Optional[int] = None
    topic_id: Optional[int] = None
    study_date: Optional[date] = None
    duration_minutes: Optional[int] = Field(default=None, ge=5, le=720)
    status: Optional[str] = None
    notes: Optional[str] = None
    achievements: Optional[str] = None
    pending_tasks: Optional[str] = None


class StudyLogOut(BaseModel):
    id: int
    subject_id: int
    subject_code: str = ""
    subject_name: str = ""
    subject_color: str = "#6366f1"
    module_id: Optional[int] = None
    module_title: Optional[str] = None
    topic_id: Optional[int] = None
    topic_title: Optional[str] = None
    study_date: date
    duration_minutes: int
    status: str
    notes: str
    achievements: str
    pending_tasks: str
    created_at: datetime

    class Config:
        from_attributes = True


# ---------- Planner & Deadlines ----------
class PlannerTaskCreate(BaseModel):
    subject_id: Optional[int] = None
    topic_id: Optional[int] = None
    title: str
    task_type: str = "study"
    scheduled_date: date = Field(default_factory=date.today)
    due_date: Optional[date] = None
    priority: str = "medium"
    estimated_minutes: int = 45
    notes: str = ""


class PlannerTaskUpdate(BaseModel):
    title: Optional[str] = None
    task_type: Optional[str] = None
    scheduled_date: Optional[date] = None
    due_date: Optional[date] = None
    priority: Optional[str] = None
    estimated_minutes: Optional[int] = None
    is_completed: Optional[bool] = None
    notes: Optional[str] = None


class PlannerTaskOut(BaseModel):
    id: int
    subject_id: Optional[int] = None
    subject_code: Optional[str] = None
    subject_name: Optional[str] = None
    subject_color: str = "#6366f1"
    topic_id: Optional[int] = None
    topic_title: Optional[str] = None
    title: str
    task_type: str
    scheduled_date: date
    due_date: Optional[date] = None
    priority: str
    estimated_minutes: int
    is_completed: bool
    notes: str

    class Config:
        from_attributes = True


class GeneratePlanRequest(BaseModel):
    target_date: date = Field(default_factory=date.today)
    target_hours: Optional[float] = None
    replace_existing_unfinished: bool = False


class RescheduleRequest(BaseModel):
    from_before_date: date = Field(default_factory=date.today)
    to_date: date = Field(default_factory=date.today)


class DeadlineCreate(BaseModel):
    subject_id: Optional[int] = None
    title: str
    deadline_type: str = "exam"
    due_date: date
    description: str = ""


class DeadlineUpdate(BaseModel):
    title: Optional[str] = None
    deadline_type: Optional[str] = None
    due_date: Optional[date] = None
    description: Optional[str] = None
    is_completed: Optional[bool] = None


class DeadlineOut(BaseModel):
    id: int
    subject_id: Optional[int] = None
    subject_code: Optional[str] = None
    subject_name: Optional[str] = None
    subject_color: str = "#6366f1"
    title: str
    deadline_type: str
    due_date: date
    description: str
    is_completed: bool
    days_remaining: int = 0

    class Config:
        from_attributes = True


# ---------- PDF Import ----------
class ParsedSyllabusImport(BaseModel):
    subjects: List[dict]
