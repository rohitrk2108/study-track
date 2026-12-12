# StudyTrack – Smart Syllabus Tracker & Daily Study Planner

A full-stack academic companion built for engineering students with **React.js + Tailwind CSS + Recharts** on the frontend and **Python FastAPI + SQLAlchemy + ReportLab/pdfplumber** on the backend.

## Features

- **PDF Syllabus Extraction**: Upload any engineering syllabus PDF to automatically extract subjects, course codes, credits, modules (Modules 1–5), topics, tutorials, and practical experiments.
- **Subject & Practical Management**: Dedicated subject pages with module-wise progress bars, practical experiment tracking, topic completion checkboxes, difficulty tags, revision status, exam date, and persistent personal notes.
- **Daily Study Log & Calendar View**: Log date, subject, module, topic, duration, status (`Not Started`, `In Progress`, `Completed`), learning notes, daily achievements, and pending tasks — automatically updating topic completion & dashboard progress.
- **Smart Study Planner**: Daily study targets, exam & assignment deadlines, intelligent plan generation prioritizing difficult and incomplete topics, daily checklist, and one-click rescheduling of unfinished tasks.
- **Dashboard & Progress Analytics**: Interactive Recharts charts (weekly/monthly study hours, subject-wise completion, completed vs. pending topics, study hours distribution, 30-day consistency matrix), study streak tracking, smart reminders, and **PDF Progress Report Export**.
- **Light & Dark Mode + Responsive UI**: Sidebar navigation on desktop, drawer navigation on mobile.

## Quick Start

### 1. Backend (FastAPI)

```powershell
cd backend
# Optional: copy .env.example to .env and configure PostgreSQL / Supabase DATABASE_URL
C:\Users\HP\AppData\Local\Python\pythoncore-3.14-64\python.exe -m uvicorn app.main:app --reload --port 8000
```

By default, SQLAlchemy uses local SQLite (`backend/studytrack.db`) for zero-config startup. To use **PostgreSQL** or **Supabase**, set `DATABASE_URL` in `backend/.env`:

```env
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@db.YOUR_PROJECT.supabase.co:5432/postgres
```

### 2. Frontend (React + Vite)

```powershell
cd frontend
npm run dev
```

Open `http://localhost:5173`, create a student account (with optional VTU Semester 3 starter subjects), or upload your own syllabus PDF.
