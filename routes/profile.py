import hashlib
import os
import re
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, session
from database import get_db_connection

profile_bp = Blueprint("profile", __name__)

DEFAULT_COURSE_INFO = "Alva's College Student"
DEFAULT_TARGET_ROLE = "Software / Web / Data Entry-Level Role"


def _format_upload_date(raw_date):
    if not raw_date:
        return "Not uploaded yet"
    try:
        return datetime.fromisoformat(str(raw_date)).strftime("%d %b %Y")
    except ValueError:
        return str(raw_date)


def _extract_links_from_text(text):
    if not text:
        return {"github": "", "linkedin": "", "portfolio": ""}
    urls = re.findall(r"https?://[^\s)\]>]+", str(text))
    github = next((u for u in urls if "github.com" in u.lower()), "")
    linkedin = next((u for u in urls if "linkedin.com" in u.lower()), "")
    portfolio = next(
        (u for u in urls if "github.com" not in u.lower() and "linkedin.com" not in u.lower()),
        ""
    )
    return {"github": github, "linkedin": linkedin, "portfolio": portfolio}


def _compute_readiness(user, resume_filename, skills):
    score = 20
    checklist = []

    if user and (user.get("full_name") or "").strip():
        score += 15
        checklist.append({"label": "Student name configured", "done": True})
    else:
        checklist.append({"label": "Add your full name", "done": False})

    course_val = (user.get("course_info") if user else "") or ""
    if course_val.strip() and course_val.strip() != DEFAULT_COURSE_INFO:
        score += 15
        checklist.append({"label": "Course & semester specified", "done": True})
    else:
        checklist.append({"label": "Specify course & semester (e.g. BCA 6th Sem)", "done": False})

    if resume_filename:
        score += 25
        checklist.append({"label": "Resume uploaded & parsed", "done": True})
    else:
        checklist.append({"label": "Upload your latest resume (PDF/DOCX)", "done": False})

    if len(skills) >= 4:
        score += 25
        checklist.append({"label": f"{len(skills)} technical skills indexed for matching", "done": True})
    elif len(skills) > 0:
        score += 12
        checklist.append({"label": f"{len(skills)} skill(s) found — add more projects/skills", "done": False})
    else:
        checklist.append({"label": "Extract skills via resume upload", "done": False})

    return min(100, score), checklist


def _load_profile_data(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT id, full_name, email, avatar_url, course_info, created_at FROM users WHERE id = ?",
            (user_id,)
        )
        user = cursor.fetchone()

        cursor.execute(
            "SELECT resume_filepath, parsed_skills, extracted_text, uploaded_at FROM resumes WHERE user_id = ? ORDER BY uploaded_at DESC, id DESC LIMIT 1",
            (user_id,)
        )
        resume = cursor.fetchone()
    finally:
        cursor.close()
        conn.close()

    skills = []
    resume_filename = None
    upload_date = "Not uploaded yet"
    extracted_text = ""

    if resume:
        filepath = resume.get("resume_filepath")
        if filepath:
            resume_filename = os.path.basename(str(filepath))
        upload_date = _format_upload_date(resume.get("uploaded_at"))
        extracted_text = str(resume.get("extracted_text") or "")
        if resume.get("parsed_skills"):
            skills = [s.strip() for s in str(resume["parsed_skills"]).split(",") if s.strip()]

    readiness_score, checklist = _compute_readiness(user, resume_filename, skills)
    detected_links = _extract_links_from_text(extracted_text)

    member_since = "Active Member"
    if user and user.get("created_at"):
        member_since = _format_upload_date(user.get("created_at"))

    return {
        "user": user,
        "resume": resume,
        "resume_filename": resume_filename,
        "upload_date": upload_date,
        "member_since": member_since,
        "skills": skills,
        "readiness_score": readiness_score,
        "checklist": checklist,
        "detected_links": detected_links,
    }


def _save_user_updates(user_id, new_name, new_course, new_password):
    conn = get_db_connection()
    cursor = conn.cursor()
    updated_fields = []
    try:
        if new_name:
            cursor.execute("UPDATE users SET full_name = ? WHERE id = ?", (new_name, user_id))
            session["full_name"] = new_name
            updated_fields.append("full name")

        if new_course:
            cursor.execute("UPDATE users SET course_info = ? WHERE id = ?", (new_course, user_id))
            session["course_info"] = new_course
            updated_fields.append("course & semester")

        if new_password:
            hashed = hashlib.sha256(new_password.encode("utf-8")).hexdigest()
            cursor.execute("UPDATE users SET password = ? WHERE id = ?", (hashed, user_id))
            updated_fields.append("password")

        conn.commit()
    finally:
        cursor.close()
        conn.close()

    return updated_fields


@profile_bp.route("/profile", methods=["GET", "POST"])
def view_profile():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user_id = session["user_id"]
    message = None
    error = None

    if request.method == "POST":
        new_name = (request.form.get("full_name") or "").strip()
        new_course = (request.form.get("course_info") or "").strip()
        target_role = (request.form.get("target_role") or "").strip()
        career_bio = (request.form.get("career_bio") or "").strip()
        github_url = (request.form.get("github_url") or "").strip()
        linkedin_url = (request.form.get("linkedin_url") or "").strip()
        portfolio_url = (request.form.get("portfolio_url") or "").strip()

        if target_role:
            session["target_role"] = target_role
        if career_bio:
            session["career_bio"] = career_bio[:400]
        session["profile_links"] = {
            "github": github_url,
            "linkedin": linkedin_url,
            "portfolio": portfolio_url,
        }

        if not new_name:
            error = "Full Name cannot be empty."
        else:
            _save_user_updates(user_id, new_name, new_course, "")
            message = "Student profile & career preferences saved successfully!"

    data = _load_profile_data(user_id)
    user = data["user"]
    course_info = (user.get("course_info") if user else "") or session.get("course_info") or DEFAULT_COURSE_INFO
    avatar_url = (user.get("avatar_url") if user else "") or session.get("avatar_url", "")
    saved_links = session.get("profile_links") or {}

    links = {
        "github": saved_links.get("github") or data["detected_links"]["github"],
        "linkedin": saved_links.get("linkedin") or data["detected_links"]["linkedin"],
        "portfolio": saved_links.get("portfolio") or data["detected_links"]["portfolio"],
    }

    return render_template(
        "profile.html",
        page_title="Student Profile",
        full_name=session.get("full_name", "Student"),
        avatar_url=avatar_url,
        course_info=course_info,
        target_role=session.get("target_role") or DEFAULT_TARGET_ROLE,
        career_bio=session.get("career_bio") or "",
        profile_links=links,
        member_since=data["member_since"],
        resume_filename=data["resume_filename"],
        upload_date=data["upload_date"],
        readiness_score=data["readiness_score"],
        checklist=data["checklist"],
        user=user,
        resume=data["resume"],
        skills=data["skills"],
        message=message,
        error=error
    )


@profile_bp.route("/career-resources")
def career_resources():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    return render_template(
        "portal_pages.html",
        page_type="resources",
        page_title="Career Resources",
        full_name=session.get("full_name", "Student"),
        avatar_url=session.get("avatar_url", ""),
        course_info=session.get("course_info", DEFAULT_COURSE_INFO),
        user=None,
        resume=None,
        skills=[],
        message=None
    )


@profile_bp.route("/settings", methods=["GET", "POST"])
def settings():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user_id = session["user_id"]
    message = None
    error = None

    if request.method == "POST":
        new_name = (request.form.get("full_name") or "").strip()
        new_course = (request.form.get("course_info") or "").strip()
        new_password = (request.form.get("new_password") or "").strip()
        confirm_password = (request.form.get("confirm_password") or "").strip()

        if new_password and len(new_password) < 6:
            error = "New password must be at least 6 characters."
        elif new_password and confirm_password and new_password != confirm_password:
            error = "Passwords do not match."
        elif not new_name:
            error = "Full Name cannot be empty."
        else:
            updated = _save_user_updates(user_id, new_name, new_course, new_password)
            if updated:
                message = f"Updated {', '.join(updated)} successfully."
            else:
                message = "Settings saved."

    data = _load_profile_data(user_id)
    user = data["user"]
    course_info = (user.get("course_info") if user else "") or session.get("course_info") or DEFAULT_COURSE_INFO
    avatar_url = (user.get("avatar_url") if user else "") or session.get("avatar_url", "")
    saved_links = session.get("profile_links") or {}

    return render_template(
        "profile.html",
        page_title="Profile & Settings",
        full_name=session.get("full_name", "Student"),
        avatar_url=avatar_url,
        course_info=course_info,
        target_role=session.get("target_role") or DEFAULT_TARGET_ROLE,
        career_bio=session.get("career_bio") or "",
        profile_links={
            "github": saved_links.get("github") or data["detected_links"]["github"],
            "linkedin": saved_links.get("linkedin") or data["detected_links"]["linkedin"],
            "portfolio": saved_links.get("portfolio") or data["detected_links"]["portfolio"],
        },
        member_since=data["member_since"],
        resume_filename=data["resume_filename"],
        upload_date=data["upload_date"],
        readiness_score=data["readiness_score"],
        checklist=data["checklist"],
        user=user,
        resume=data["resume"],
        skills=data["skills"],
        message=message,
        error=error
    )


@profile_bp.route("/help-support")
def help_support():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    return render_template(
        "portal_pages.html",
        page_type="help",
        page_title="Help & Support",
        full_name=session.get("full_name", "Student"),
        avatar_url=session.get("avatar_url", ""),
        course_info=session.get("course_info", DEFAULT_COURSE_INFO),
        user=None,
        resume=None,
        skills=[],
        message=None
    )