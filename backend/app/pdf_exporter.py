import io
from datetime import date
from typing import List

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def generate_progress_report_pdf(
    user_name: str,
    user_email: str,
    semester: int,
    summary: dict,
    subjects: List[dict],
    recent_logs: List[dict],
    upcoming_deadlines: List[dict],
) -> bytes:
    """Build a polished PDF progress report for the student using ReportLab."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=0.6 * inch,
        leftMargin=0.6 * inch,
        topMargin=0.6 * inch,
        bottomMargin=0.6 * inch,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "StudyTrackTitle",
        parent=styles["Heading1"],
        fontSize=20,
        textColor=colors.HexColor("#312e81"),
        spaceAfter=4,
    )
    subtitle_style = ParagraphStyle(
        "StudyTrackSub",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#475569"),
        spaceAfter=14,
    )
    section_style = ParagraphStyle(
        "StudyTrackSection",
        parent=styles["Heading2"],
        fontSize=13,
        textColor=colors.HexColor("#1e293b"),
        spaceBefore=12,
        spaceAfter=6,
    )

    elements = [
        Paragraph("StudyTrack – Academic Progress Report", title_style),
        Paragraph(
            f"Student: <b>{user_name}</b> ({user_email}) &nbsp;|&nbsp; Semester {semester} &nbsp;|&nbsp; Generated: {date.today().isoformat()}",
            subtitle_style,
        ),
    ]

    # Overview KPI Table
    kpi_data = [
        ["Total Subjects", "Total Topics", "Completed", "Pending", "Completion %", "Study Hours", "Current Streak"],
        [
            str(summary.get("total_subjects", 0)),
            str(summary.get("total_topics", 0)),
            str(summary.get("completed_topics", 0)),
            str(summary.get("pending_topics", 0)),
            f"{summary.get('overall_completion', 0)}%",
            f"{summary.get('total_study_hours', 0)} hrs",
            f"{summary.get('current_streak', 0)} days",
        ],
    ]
    kpi_table = Table(kpi_data, colWidths=[0.95 * inch] * 7)
    kpi_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4f46e5")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#eef2ff")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    elements.append(kpi_table)
    elements.append(Spacer(1, 12))

    # Subject-wise Breakdown
    elements.append(Paragraph("Subject-wise Syllabus & Study Hours Summary", section_style))
    subj_rows = [["Code", "Subject Name", "Type", "Completed / Total", "Progress", "Hours"]]
    for s in subjects:
        subj_rows.append(
            [
                s["code"],
                s["name"][:38],
                s["subject_type"].upper(),
                f"{s['completed_topics']} / {s['total_topics']}",
                f"{s['progress_percentage']}%",
                f"{s['study_hours']} h",
            ]
        )
    if len(subj_rows) == 1:
        subj_rows.append(["-", "No subjects added yet", "-", "0 / 0", "0%", "0 h"])

    subj_table = Table(subj_rows, colWidths=[0.95 * inch, 2.55 * inch, 0.8 * inch, 1.05 * inch, 0.7 * inch, 0.65 * inch])
    subj_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e293b")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elements.append(subj_table)
    elements.append(Spacer(1, 10))

    # Recent Daily Study Logs
    elements.append(Paragraph("Recent Daily Study Logs", section_style))
    log_rows = [["Date", "Subject", "Topic", "Duration", "Status"]]
    for log in recent_logs[:12]:
        log_rows.append(
            [
                str(log["study_date"]),
                log.get("subject_code", "-"),
                (log.get("topic_title") or "General Revision")[:38],
                f"{log['duration_minutes']} min",
                log["status"].replace("_", " ").title(),
            ]
        )
    if len(log_rows) == 1:
        log_rows.append(["-", "-", "No study logs recorded", "-", "-"])

    log_table = Table(log_rows, colWidths=[0.95 * inch, 0.95 * inch, 2.75 * inch, 0.95 * inch, 1.1 * inch])
    log_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f766e")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f0fdfa")]),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elements.append(log_table)

    # Upcoming Exams & Deadlines
    if upcoming_deadlines:
        elements.append(Spacer(1, 10))
        elements.append(Paragraph("Upcoming Exams & Assignment Deadlines", section_style))
        dl_rows = [["Due Date", "Type", "Subject", "Title"]]
        for dl in upcoming_deadlines[:10]:
            dl_rows.append(
                [
                    str(dl["due_date"]),
                    dl["deadline_type"].replace("_", " ").upper(),
                    dl.get("subject_code") or "General",
                    dl["title"][:45],
                ]
            )
        dl_table = Table(dl_rows, colWidths=[1.0 * inch, 1.0 * inch, 1.0 * inch, 3.7 * inch])
        dl_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#b45309")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                    ("TOPPADDING", (0, 0), (-1, -1), 6),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )
        elements.append(dl_table)

    doc.build(elements)
    return buffer.getvalue()
