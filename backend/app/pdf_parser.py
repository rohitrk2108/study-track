import io
import re
from typing import Any, Dict, List

import pdfplumber
from pypdf import PdfReader

PALETTE = [
    "#6366f1",
    "#10b981",
    "#f59e0b",
    "#ec4899",
    "#06b6d4",
    "#8b5cf6",
    "#ef4444",
    "#14b8a6",
    "#3b82f6",
]

COURSE_CODE_RE = re.compile(r"\b(\d?[A-Z]{2,6}\d{3}[A-Z]?)\b")
MODULE_RE = re.compile(r"^(?:Module|MODULE|Unit|UNIT)\s*[-–:]?\s*(\d+)\s*(?:[:\-–]\s*(.+))?$", re.IGNORECASE)
HOURS_RE = re.compile(r"Number\s+of\s+Hours\s*:\s*(\d+)", re.IGNORECASE)


def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    """Extract text page-by-page using pdfplumber with pypdf fallback."""
    pages_text: List[str] = []
    try:
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            for page in pdf.pages:
                txt = page.extract_text() or ""
                if txt.strip():
                    pages_text.append(txt)
    except Exception:
        pages_text = []

    if not pages_text:
        reader = PdfReader(io.BytesIO(pdf_bytes))
        for page in reader.pages:
            txt = page.extract_text() or ""
            if txt.strip():
                pages_text.append(txt)

    return "\n".join(pages_text)


def _split_topics_from_block(block: str) -> List[str]:
    """Split module prose into clean individual study topics."""
    cleaned_lines = []
    for raw_line in block.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if re.match(r"^\[?Textbook", line, re.IGNORECASE):
            continue
        if re.match(r"^Textbook[-\s\d:]+", line, re.IGNORECASE):
            continue
        if re.match(r"^Number\s+of\s+Hours", line, re.IGNORECASE):
            continue
        if re.match(r"^\d{6,8}$", line):  # footer date stamps like 17082026
            continue
        if re.match(r"^\d{1,2}$", line):  # page numbers
            continue
        cleaned_lines.append(line)

    joined = " ".join(cleaned_lines)
    joined = re.sub(r"\s+", " ", joined).strip()
    if not joined:
        return []

    # Split on semicolons, periods followed by space, or top-level commas outside parentheses
    parts: List[str] = []
    buf = []
    paren_depth = 0
    for ch in joined:
        if ch == "(":
            paren_depth += 1
            buf.append(ch)
        elif ch == ")":
            paren_depth = max(0, paren_depth - 1)
            buf.append(ch)
        elif ch in (";", ",") and paren_depth == 0:
            item = "".join(buf).strip(" .:-–")
            if item:
                parts.append(item)
            buf = []
        elif ch == "." and paren_depth == 0:
            item = "".join(buf).strip(" .:-–")
            if item and len(item) > 2:
                parts.append(item)
            buf = []
        else:
            buf.append(ch)

    tail = "".join(buf).strip(" .:-–")
    if tail and len(tail) > 2:
        parts.append(tail)

    # Filter tiny noise & deduplicate while preserving order
    result: List[str] = []
    seen = set()
    for p in parts:
        p = re.sub(r"\s+", " ", p).strip()
        if len(p) < 3:
            continue
        key = p.lower()
        if key not in seen:
            seen.add(key)
            result.append(p[:380])
    return result


def _extract_numbered_items(text: str) -> List[str]:
    """Extract numbered practical experiments or problem statements."""
    items: List[str] = []
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    current: List[str] = []
    for ln in lines:
        if re.match(r"^(Note:|Suggested|Textbooks|Reference|Web links|Teaching-Learning|Assessment|Rubrics|Continuous|Passing)", ln, re.IGNORECASE):
            if current:
                items.append(" ".join(current).strip())
                current = []
            break
        if re.match(r"^\d{6,8}$", ln) or re.match(r"^\d{1,2}$", ln):
            continue
        m = re.match(r"^(\d{1,2})\.\s+(.+)$", ln)
        if m:
            if current:
                items.append(" ".join(current).strip())
            current = [m.group(2).strip()]
        elif current and not re.match(r"^[a-d]\.|^[ivx]+\.", ln, re.IGNORECASE):
            current.append(ln)
    if current:
        items.append(" ".join(current).strip())
    return [re.sub(r"\s+", " ", it)[:380] for it in items if len(it.strip()) > 6]


def parse_syllabus_pdf(pdf_bytes: bytes, filename: str = "syllabus.pdf") -> Dict[str, Any]:
    """
    Parse an engineering syllabus PDF into structured subjects, modules,
    topics, tutorials, and practical experiments.
    """
    full_text = extract_text_from_pdf(pdf_bytes)
    if not full_text.strip():
        return {"filename": filename, "subjects": [], "raw_chars": 0}

    lines = full_text.splitlines()
    # Identify course-code header anchors
    course_starts: List[Dict[str, Any]] = []
    for idx, line in enumerate(lines):
        if "Course Code" in line:
            code_match = COURSE_CODE_RE.search(line)
            if not code_match:
                continue
            code = code_match.group(1)
            # Look 1-3 lines above for the Subject Name
            subject_name = ""
            for back in range(1, 5):
                if idx - back < 0:
                    break
                cand = lines[idx - back].strip()
                if (
                    cand
                    and not cand.isdigit()
                    and "template" not in cand.lower()
                    and "scheme" not in cand.lower()
                    and len(cand) > 3
                ):
                    subject_name = cand
                    break
            if not subject_name:
                subject_name = f"Course {code}"

            # Check nearby metadata lines for Type of Course, Credits, Semester
            meta_chunk = "\n".join(lines[idx : min(len(lines), idx + 10)])
            credits_match = re.search(r"Credits\s+(\d+)", meta_chunk, re.IGNORECASE)
            sem_match = re.search(r"Semester\s+(\d+)", meta_chunk, re.IGNORECASE)
            type_match = re.search(r"Type\s+of\s+[Cc]ourse\s+([A-Za-z/]+)", meta_chunk)
            exam_match = re.search(r"Examination\s+type[^\n]*?(Theory|Practical)", meta_chunk, re.IGNORECASE)

            raw_type = type_match.group(1).upper() if type_match else ""
            if "IPCC" in raw_type:
                subj_type = "ipcc"
            elif "PCCL" in raw_type or (exam_match and exam_match.group(1).lower() == "practical") or "LAB" in subject_name.upper():
                subj_type = "practical"
            elif "PROJECT" in subject_name.upper() or "BCP" in code:
                subj_type = "project"
            else:
                subj_type = "theory"

            course_starts.append(
                {
                    "line_idx": idx,
                    "code": code,
                    "name": re.sub(r"\s+", " ", subject_name).strip(),
                    "credits": int(credits_match.group(1)) if credits_match else 3,
                    "semester": int(sem_match.group(1)) if sem_match else 3,
                    "subject_type": subj_type,
                }
            )

    # Deduplicate same course code if repeated
    unique_starts: List[Dict[str, Any]] = []
    seen_codes = set()
    for cs in course_starts:
        if cs["code"] not in seen_codes:
            seen_codes.add(cs["code"])
            unique_starts.append(cs)

    subjects: List[Dict[str, Any]] = []

    if not unique_starts:
        # Generic fallback: single subject parsed from filename + modules/units
        unique_starts = [
            {
                "line_idx": 0,
                "code": "SYL101",
                "name": filename.rsplit(".", 1)[0].replace("_", " ").replace("-", " ").title(),
                "credits": 3,
                "semester": 3,
                "subject_type": "theory",
            }
        ]

    for s_idx, cs in enumerate(unique_starts):
        start_line = cs["line_idx"]
        end_line = unique_starts[s_idx + 1]["line_idx"] if s_idx + 1 < len(unique_starts) else len(lines)
        chunk_lines = lines[start_line:end_line]
        chunk_text = "\n".join(chunk_lines)

        modules: List[Dict[str, Any]] = []

        # Parse Module-1..Module-5
        mod_positions: List[Dict[str, Any]] = []
        stop_markers = (
            "TUTORIAL COMPONENT",
            "PRACTICAL COMPONENT",
            "SET OF EXPERIMENTS",
            "PART – A",
            "PART - A",
            "Suggested Learning Resources",
            "SET OF PROJECT ACTIVITIES",
        )
        for i, ln in enumerate(chunk_lines):
            stripped = ln.strip()
            m = MODULE_RE.match(stripped)
            if m:
                mod_num = int(m.group(1))
                mod_title = m.group(2).strip() if m.group(2) else f"Module {mod_num}"
                mod_positions.append({"idx": i, "number": mod_num, "title": mod_title})
            elif mod_positions and any(stripped.upper().startswith(sm.upper()) for sm in stop_markers):
                mod_positions.append({"idx": i, "stop": True})
                break

        for m_i, mp in enumerate(mod_positions):
            if mp.get("stop"):
                continue
            m_start = mp["idx"] + 1
            m_end = mod_positions[m_i + 1]["idx"] if m_i + 1 < len(mod_positions) else len(chunk_lines)
            mod_block = "\n".join(chunk_lines[m_start:m_end])
            hrs_match = HOURS_RE.search(mod_block)
            hrs = float(hrs_match.group(1)) if hrs_match else 8.0
            topic_titles = _split_topics_from_block(mod_block)
            if not topic_titles:
                topic_titles = [mp["title"]]

            topics = []
            for t_i, t_title in enumerate(topic_titles[:25]):
                topics.append(
                    {
                        "title": t_title,
                        "difficulty": "hard" if ("theorem" in t_title.lower() or "algorithm" in t_title.lower() or "pipelining" in t_title.lower()) else "medium",
                        "estimated_hours": round(max(0.5, hrs / max(1, len(topic_titles[:25]))), 1),
                        "order_index": t_i + 1,
                    }
                )
            modules.append(
                {
                    "number": mp["number"],
                    "title": f"Module {mp['number']}: {mp['title']}" if not mp["title"].lower().startswith("module") else mp["title"],
                    "module_type": "module",
                    "target_hours": hrs,
                    "order_index": len(modules) + 1,
                    "topics": topics,
                }
            )

        # Parse Practical Component / Set of Experiments / CCA Problem Statements
        prac_markers = [
            ("PRACTICAL COMPONENT OF IPCC", "Practical Experiments", "practical"),
            ("PART – A", "Part A: Fixed Set of Experiments", "practical"),
            ("PART – B", "Part B: Open Ended Experiments", "practical"),
            ("SET OF EXPERIMENTS", "Laboratory Experiments", "practical"),
            ("List of Problem Statements:", "CCA Lab / Problem Statements", "practical"),
            ("List of Problems:", "CCA Implementation Problems", "practical"),
            ("TUTORIAL COMPONENT OF PCC", "Tutorial Problem Solving", "tutorial"),
        ]
        for marker, title, mtype in prac_markers:
            pos = chunk_text.find(marker)
            if pos != -1:
                sub_text = chunk_text[pos + len(marker) : pos + len(marker) + 6000]
                # Bound before next major section
                for boundary in ("PART – B", "Suggested Learning Resources", "Rubrics for"):
                    if boundary != marker:
                        b_pos = sub_text.find(boundary)
                        if b_pos != -1:
                            sub_text = sub_text[:b_pos]
                items = _extract_numbered_items(sub_text)
                if items:
                    modules.append(
                        {
                            "number": len(modules) + 1,
                            "title": title,
                            "module_type": mtype,
                            "target_hours": float(len(items) * 2),
                            "order_index": len(modules) + 1,
                            "topics": [
                                {
                                    "title": f"Exp {i + 1}: {item}" if mtype == "practical" else item,
                                    "difficulty": "medium",
                                    "estimated_hours": 2.0,
                                    "order_index": i + 1,
                                }
                                for i, item in enumerate(items[:20])
                            ],
                        }
                    )

        # Fallback if a project or unstructured subject had no modules detected
        if not modules:
            modules.append(
                {
                    "number": 1,
                    "title": "Core Syllabus & Activities",
                    "module_type": "project" if cs["subject_type"] == "project" else "module",
                    "target_hours": 15.0,
                    "order_index": 1,
                    "topics": [
                        {
                            "title": f"Unit 1: {cs['name']} Fundamentals & Milestones",
                            "difficulty": "medium",
                            "estimated_hours": 3.0,
                            "order_index": 1,
                        }
                    ],
                }
            )

        subjects.append(
            {
                "code": cs["code"],
                "name": cs["name"],
                "subject_type": cs["subject_type"],
                "credits": cs["credits"],
                "semester": cs["semester"],
                "scheme": "2025",
                "color": PALETTE[s_idx % len(PALETTE)],
                "modules": modules,
            }
        )

    return {
        "filename": filename,
        "raw_chars": len(full_text),
        "subject_count": len(subjects),
        "subjects": subjects,
    }
