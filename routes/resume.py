import os
from datetime import datetime
from werkzeug.utils import secure_filename
from flask import Blueprint, render_template, request, redirect, url_for, session
from config import Config
from database import get_db_connection
from services.resume_parser import extract_text_from_file
from services.skill_extractor import extract_skills, analyze_resume_ai
from services.job_api import fetch_jobs
from services.matching import calculate_job_matches

resume_bp = Blueprint("resume", __name__)

DEFAULT_COURSE_INFO = "Alva's College Student"
HIGH_DEMAND_SKILLS = [
    "Python",
    "JavaScript",
    "SQL",
    "MySQL",
    "Git",
    "HTML",
    "CSS",
    "REST APIs",
    "Excel",
    "Communication",
]


def _allowed_file(filename):
    if not filename or "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in Config.ALLOWED_EXTENSIONS


def _format_upload_date(raw_date):
    if not raw_date:
        return "Recent"
    try:
        return datetime.fromisoformat(str(raw_date)).strftime("%d %b %Y")
    except ValueError:
        return str(raw_date)


def _load_user_header_info(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT full_name, avatar_url, course_info FROM users WHERE id = ?",
            (user_id,)
        )
        row = cursor.fetchone()
    finally:
        cursor.close()
        conn.close()

    full_name = (row.get("full_name") if row else "") or session.get("full_name") or "Student"
    avatar_url = (row.get("avatar_url") if row else "") or session.get("avatar_url") or ""
    course_info = (row.get("course_info") if row else "") or session.get("course_info") or DEFAULT_COURSE_INFO
    return full_name, avatar_url, course_info


def _load_latest_resume(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT resume_filepath, parsed_skills, uploaded_at FROM resumes WHERE user_id = ? ORDER BY uploaded_at DESC, id DESC LIMIT 1",
            (user_id,)
        )
        return cursor.fetchone()
    finally:
        cursor.close()
        conn.close()


def _compute_recommended_gaps(skills_list, top_jobs=None):
    existing_lower = {s.strip().lower() for s in skills_list if s.strip()}
    gaps = []

    try:
        ranked = top_jobs if top_jobs is not None else calculate_job_matches(skills_list, fetch_jobs())
        for job in ranked[:6]:
            for req in (job.get("missing_skills") or job.get("skills") or []):
                req_clean = str(req).strip()
                if req_clean and req_clean.lower() not in existing_lower and req_clean not in gaps:
                    gaps.append(req_clean)
    except Exception:
        pass

    for candidate in HIGH_DEMAND_SKILLS:
        if candidate.lower() not in existing_lower and candidate not in gaps:
            gaps.append(candidate)

    return gaps[:6]


@resume_bp.route("/upload", methods=["GET", "POST"])
def upload_resume():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user_id = session["user_id"]
    error = None
    success = None
    latest_text = ""

    if request.method == "POST":
        file = request.files.get("resume_file") or request.files.get("resume")

        if not file or not file.filename:
            error = "Please select a PDF or DOCX resume file to upload."
        elif not _allowed_file(file.filename):
            error = "Unsupported file format. Please upload a .pdf or .docx file."
        else:
            os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
            safe_name = secure_filename(file.filename)
            stored_name = f"user_{user_id}_{safe_name}"
            filepath = os.path.join(Config.UPLOAD_FOLDER, stored_name)
            file.save(filepath)

            extracted_text = extract_text_from_file(filepath)
            if not extracted_text or not extracted_text.strip():
                error = "File saved, but no readable text could be extracted. Make sure your PDF or DOCX uses selectable text rather than a scanned image."
            else:
                latest_text = extracted_text
                session["last_resume_text"] = extracted_text[:15000]
                skills = extract_skills(extracted_text)
                skills_csv = ", ".join(skills)

                conn = get_db_connection()
                cursor = conn.cursor()
                try:
                    cursor.execute(
                        "INSERT INTO resumes (user_id, resume_filepath, parsed_skills) VALUES (?, ?, ?)",
                        (user_id, filepath, skills_csv)
                    )
                    conn.commit()
                finally:
                    cursor.close()
                    conn.close()

                if skills:
                    success = f"AI resume analysis complete! Detected {len(skills)} skills and updated your Karnataka job recommendations."
                else:
                    success = "Resume saved, but no catalog skills were detected yet. Add clear skill keywords (like Python, SQL, Excel, Tally, Git) in your resume."

    full_name, avatar_url, course_info = _load_user_header_info(user_id)
    latest = _load_latest_resume(user_id)

    latest_filename = None
    upload_date = None
    latest_skills = []

    if latest:
        if latest.get("resume_filepath"):
            latest_filename = os.path.basename(str(latest["resume_filepath"]))
        upload_date = _format_upload_date(latest.get("uploaded_at"))
        if latest.get("parsed_skills"):
            latest_skills = [s.strip() for s in str(latest["parsed_skills"]).split(",") if s.strip()]

    if not latest_text:
        latest_text = str(session.get("last_resume_text") or "")
        if not latest_text and latest_skills:
            latest_text = "Skills: " + ", ".join(latest_skills)

    ai_report = analyze_resume_ai(latest_text, latest_skills) if (latest_filename or latest_text) else None
    ranked_jobs = calculate_job_matches(latest_skills, fetch_jobs())
    recommended_apply_jobs = ranked_jobs[:5]
    suggested_gaps = _compute_recommended_gaps(latest_skills, ranked_jobs)

    return render_template(
        "upload_resume.html",
        full_name=full_name,
        avatar_url=avatar_url,
        course_info=course_info,
        error=error,
        success=success,
        latest_filename=latest_filename,
        upload_date=upload_date,
        latest_skills=latest_skills,
        ai_report=ai_report,
        recommended_apply_jobs=recommended_apply_jobs,
        suggested_gaps=suggested_gaps
    )