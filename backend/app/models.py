from datetime import datetime, date
from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from app.database import Base


class User(Base):
    """Registered engineering student account."""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    college = Column(String(160), default="VTU Engineering")
    branch = Column(String(120), default="Computer Science & Engineering")
    semester = Column(Integer, default=3)
    daily_target_hours = Column(Float, default=3.0)
    role = Column(String(20), default="student", nullable=False)  # student, owner
    created_at = Column(DateTime, default=datetime.utcnow)

    subjects = relationship("Subject", back_populates="user", cascade="all, delete-orphan")
    study_logs = relationship("StudyLog", back_populates="user", cascade="all, delete-orphan")
    planner_tasks = relationship("PlannerTask", back_populates="user", cascade="all, delete-orphan")
    deadlines = relationship("Deadline", back_populates="user", cascade="all, delete-orphan")

    @property
    def is_owner(self) -> bool:
        return self.role == "owner"


class Subject(Base):
    """Academic subject / course with modules, practicals, and notes."""

    __tablename__ = "subjects"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    code = Column(String(40), nullable=False)
    name = Column(String(200), nullable=False)
    subject_type = Column(String(40), default="theory")  # theory, ipcc, practical, project
    credits = Column(Integer, default=3)
    semester = Column(Integer, default=3)
    scheme = Column(String(40), default="2025")
    cie_marks = Column(Integer, default=50)
    see_marks = Column(Integer, default=50)
    color = Column(String(20), default="#6366f1")
    personal_notes = Column(Text, default="")
    revision_status = Column(String(40), default="not_started")  # not_started, first_pass, revised, mastered
    exam_date = Column(Date, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="subjects")
    modules = relationship("Module", back_populates="subject", cascade="all, delete-orphan", order_by="Module.order_index")
    topics = relationship("Topic", back_populates="subject", cascade="all, delete-orphan")
    study_logs = relationship("StudyLog", back_populates="subject", cascade="all, delete-orphan")
    planner_tasks = relationship("PlannerTask", back_populates="subject", cascade="all, delete-orphan")
    deadlines = relationship("Deadline", back_populates="subject", cascade="all, delete-orphan")


class Module(Base):
    """Module, practical set, tutorial set, or project phase inside a subject."""

    __tablename__ = "modules"

    id = Column(Integer, primary_key=True, index=True)
    subject_id = Column(Integer, ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False, index=True)
    number = Column(Integer, default=1)
    title = Column(String(255), nullable=False)
    module_type = Column(String(40), default="module")  # module, practical, tutorial, project
    target_hours = Column(Float, default=8.0)
    order_index = Column(Integer, default=1)

    subject = relationship("Subject", back_populates="modules")
    topics = relationship("Topic", back_populates="module", cascade="all, delete-orphan", order_by="Topic.order_index")
    study_logs = relationship("StudyLog", back_populates="module")


class Topic(Base):
    """Individual syllabus topic or practical experiment."""

    __tablename__ = "topics"

    id = Column(Integer, primary_key=True, index=True)
    module_id = Column(Integer, ForeignKey("modules.id", ondelete="CASCADE"), nullable=False, index=True)
    subject_id = Column(Integer, ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(400), nullable=False)
    description = Column(Text, default="")
    difficulty = Column(String(20), default="medium")  # easy, medium, hard
    status = Column(String(20), default="not_started")  # not_started, in_progress, completed
    is_completed = Column(Boolean, default=False)
    estimated_hours = Column(Float, default=1.0)
    revision_status = Column(String(30), default="none")  # none, needs_revision, revised
    notes = Column(Text, default="")
    order_index = Column(Integer, default=1)
    completed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    module = relationship("Module", back_populates="topics")
    subject = relationship("Subject", back_populates="topics")
    study_logs = relationship("StudyLog", back_populates="topic")
    planner_tasks = relationship("PlannerTask", back_populates="topic")


class StudyLog(Base):
    """Historical record of a student's daily study session."""

    __tablename__ = "study_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    subject_id = Column(Integer, ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False, index=True)
    module_id = Column(Integer, ForeignKey("modules.id", ondelete="SET NULL"), nullable=True)
    topic_id = Column(Integer, ForeignKey("topics.id", ondelete="SET NULL"), nullable=True)
    study_date = Column(Date, default=date.today, nullable=False, index=True)
    duration_minutes = Column(Integer, default=60, nullable=False)
    status = Column(String(20), default="in_progress")  # not_started, in_progress, completed
    notes = Column(Text, default="")
    achievements = Column(Text, default="")
    pending_tasks = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="study_logs")
    subject = relationship("Subject", back_populates="study_logs")
    module = relationship("Module", back_populates="study_logs")
    topic = relationship("Topic", back_populates="study_logs")


class PlannerTask(Base):
    """Scheduled daily study planner task."""

    __tablename__ = "planner_tasks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    subject_id = Column(Integer, ForeignKey("subjects.id", ondelete="SET NULL"), nullable=True)
    topic_id = Column(Integer, ForeignKey("topics.id", ondelete="SET NULL"), nullable=True)
    title = Column(String(300), nullable=False)
    task_type = Column(String(30), default="study")  # study, revision, exam, assignment
    scheduled_date = Column(Date, default=date.today, nullable=False, index=True)
    due_date = Column(Date, nullable=True)
    priority = Column(String(20), default="medium")  # high, medium, low
    estimated_minutes = Column(Integer, default=45)
    is_completed = Column(Boolean, default=False)
    notes = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="planner_tasks")
    subject = relationship("Subject", back_populates="planner_tasks")
    topic = relationship("Topic", back_populates="planner_tasks")


class Deadline(Base):
    """Upcoming examinations, IA tests, lab tests, and assignment deadlines."""

    __tablename__ = "deadlines"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    subject_id = Column(Integer, ForeignKey("subjects.id", ondelete="SET NULL"), nullable=True)
    title = Column(String(250), nullable=False)
    deadline_type = Column(String(30), default="exam")  # exam, assignment, ia_test, lab_test
    due_date = Column(Date, nullable=False, index=True)
    description = Column(Text, default="")
    is_completed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="deadlines")
    subject = relationship("Subject", back_populates="deadlines")
