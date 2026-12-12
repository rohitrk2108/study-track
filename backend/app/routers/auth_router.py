from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth import create_access_token, get_current_user, hash_password, verify_password
from app.database import get_db
from app.models import User
from app.schemas import TokenOut, UserCreate, UserLogin, UserOut, UserUpdate
from app.seed_data import seed_demo_data_for_user

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", response_model=TokenOut, status_code=status.HTTP_201_CREATED)
def register(payload: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email.lower()).first()
    if existing:
        raise HTTPException(status_code=400, detail="An account with this email already exists")

    user = User(
        name=payload.name.strip(),
        email=payload.email.lower(),
        password_hash=hash_password(payload.password),
        college=payload.college,
        branch=payload.branch,
        semester=payload.semester,
        daily_target_hours=payload.daily_target_hours,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    if payload.load_sample_syllabus:
        seed_demo_data_for_user(db, user)

    token = create_access_token(user.id, user.email)
    return {"access_token": token, "token_type": "bearer", "user": user}


@router.post("/login", response_model=TokenOut)
def login(payload: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower()).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token(user.id, user.email)
    return {"access_token": token, "token_type": "bearer", "user": user}


@router.post("/demo", response_model=TokenOut)
def login_demo(db: Session = Depends(get_db)):
    """Sign in or initialize the pre-seeded VTU Semester 3 demo student account."""
    demo_email = "student@studytrack.edu"
    user = db.query(User).filter(User.email == demo_email).first()
    if not user:
        user = User(
            name="Aarav Sharma",
            email=demo_email,
            password_hash=hash_password("StudyTrack@2026"),
            college="VTU Engineering",
            branch="Computer Science & Engineering",
            semester=3,
            daily_target_hours=3.0,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        seed_demo_data_for_user(db, user)

    token = create_access_token(user.id, user.email)
    return {"access_token": token, "token_type": "bearer", "user": user}


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user


@router.put("/profile", response_model=UserOut)
def update_profile(
    payload: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    for field, val in payload.model_dump(exclude_unset=True).items():
        setattr(current_user, field, val)
    db.commit()
    db.refresh(current_user)
    return current_user
