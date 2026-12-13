import io
import uuid
from datetime import date
from fastapi.testclient import TestClient
from reportlab.pdfgen import canvas

from app.main import app

client = TestClient(app)


def _make_sample_syllabus_pdf() -> bytes:
    buf = io.BytesIO()
    c = canvas.Canvas(buf)
    lines = [
        "COMPUTER NETWORKS",
        "Course Code 1BCS401 Scheme 2025",
        "Type of Course PCC Semester 4",
        "Credits 4 Total Marks 100",
        "Module-1: Physical and Data Link Layer",
        "OSI Model, TCP/IP Protocol Suite, Framing, Error Detection and Correction.",
        "Number of Hours: 8",
        "Module-2: Network Layer",
        "IPv4 Addressing, Subnetting, Routing Algorithms, Distance Vector and Link State.",
        "Number of Hours: 10",
        "PRACTICAL COMPONENT OF IPCC",
        "1. Implement CRC error detection in C.",
        "2. Simulate Distance Vector Routing algorithm.",
    ]
    y = 780
    for ln in lines:
        c.drawString(50, y, ln)
        y -= 20
    c.save()
    return buf.getvalue()


def test_full_backend_flow():
    # 1. Health
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

    # 2. Verify demo & sample-syllabus endpoints are removed, register fresh user
    assert client.post("/api/auth/demo").status_code == 404
    email = f"test_{uuid.uuid4().hex[:8]}@studytrack.edu"
    r = client.post(
        "/api/auth/register",
        json={
            "name": "Test Student",
            "email": email,
            "password": "Password123!",
            "semester": 3,
            "daily_target_hours": 3.0,
        },
    )
    assert r.status_code == 201
    token = r.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    assert client.post("/api/syllabus/load-sample", headers=headers).status_code == 404

    # 3. PDF upload parsing + import
    pdf_bytes = _make_sample_syllabus_pdf()
    up = client.post(
        "/api/syllabus/upload-pdf?auto_import=true",
        headers=headers,
        files={"file": ("cn_syllabus.pdf", pdf_bytes, "application/pdf")},
    )
    assert up.status_code == 200
    parsed = up.json()
    assert parsed["subject_count"] >= 1
    assert parsed["subjects"][0]["code"] == "1BCS401"
    assert len(parsed["subjects"][0]["modules"]) >= 2

    # 4. Dashboard & subjects
    dash = client.get("/api/dashboard", headers=headers)
    assert dash.status_code == 200
    d = dash.json()
    assert d["summary"]["total_subjects"] >= 1
    assert d["summary"]["total_topics"] >= 4
    assert len(d["weekly_activity"]) == 7

    # 5. Subject detail & topic toggle
    subj_id = d["subject_progress"][0]["id"]
    detail = client.get(f"/api/subjects/{subj_id}", headers=headers)
    assert detail.status_code == 200
    modules = detail.json()["modules"]
    assert len(modules) >= 2
    first_topic = modules[0]["topics"][0]
    t_upd = client.put(
        f"/api/topics/{first_topic['id']}",
        headers=headers,
        json={"is_completed": True, "revision_status": "revised"},
    )
    assert t_upd.status_code == 200
    assert t_upd.json()["is_completed"] is True

    # 6. Daily study log creation & auto topic sync
    target_topic = modules[0]["topics"][-1]
    log_res = client.post(
        "/api/logs",
        headers=headers,
        json={
            "subject_id": subj_id,
            "module_id": modules[0]["id"],
            "topic_id": target_topic["id"],
            "study_date": date.today().isoformat(),
            "duration_minutes": 45,
            "status": "completed",
            "notes": "Completed OSI and framing concepts",
            "achievements": "Solved 5 CRC problems",
            "pending_tasks": "None",
        },
    )
    assert log_res.status_code == 201

    # 7. Smart planner generate & reschedule
    gen = client.post(
        "/api/planner/generate",
        headers=headers,
        json={"target_date": date.today().isoformat(), "target_hours": 3.0},
    )
    assert gen.status_code == 200

    resched = client.post(
        "/api/planner/reschedule-unfinished",
        headers=headers,
        json={
            "from_before_date": date.today().isoformat(),
            "to_date": date.today().isoformat(),
        },
    )
    assert resched.status_code == 200

    # 8. PDF report export
    rep = client.get("/api/reports/export-pdf", headers=headers)
    assert rep.status_code == 200
    assert rep.headers["content-type"] == "application/pdf"
    assert rep.content.startswith(b"%PDF")

    print("ALL_BACKEND_TESTS_PASSED")


if __name__ == "__main__":
    test_full_backend_flow()
