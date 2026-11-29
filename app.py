import os
from datetime import datetime
from flask import Flask, jsonify, render_template, redirect, request, url_for, session
from werkzeug.middleware.proxy_fix import ProxyFix
from config import Config
from database import init_db, get_db_connection
from routes.auth import auth_bp, init_oauth
from routes.resume import resume_bp
from routes.jobs import jobs_bp
from routes.profile import profile_bp
from services.job_api import fetch_jobs
from services.matching import calculate_job_matches, calculate_resume_strength

app = Flask(__name__)
app.config.from_object(Config)
app.secret_key = Config.SECRET_KEY
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

init_oauth(app)

app.register_blueprint(auth_bp)
app.register_blueprint(resume_bp)
app.register_blueprint(jobs_bp)
app.register_blueprint(profile_bp)

os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
with app.app_context():
    init_db()


def _get_user_dashboard_context(user_id):
    full_name = session.get("full_name", "Student")
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT avatar_url, course_info FROM users WHERE id = ?", (user_id,))
        u_row = cursor.fetchone()
        avatar_url = (u_row.get("avatar_url") if u_row else "") or session.get("avatar_url", "")
        course_info = (u_row.get("course_info") if u_row else "") or session.get("course_info") or "Alva's College Student"

        cursor.execute(
            "SELECT resume_filepath, parsed_skills, uploaded_at FROM resumes WHERE user_id = ? ORDER BY uploaded_at DESC, id DESC LIMIT 1",
            (user_id,)
        )
        resume_record = cursor.fetchone()

        cursor.execute(
            "SELECT action_type, COUNT(*) AS total FROM job_actions WHERE user_id = ? GROUP BY action_type",
            (user_id,)
        )
        counts = {row["action_type"]: row["total"] for row in cursor.fetchall()}
    finally:
        cursor.close()
        conn.close()

    resume_filename = None
    upload_date = None
    skills_list = []

    if resume_record:
        filepath = resume_record["resume_filepath"]
        resume_filename = os.path.basename(filepath) if filepath else None

        raw_date = resume_record["uploaded_at"]
        if raw_date:
            try:
                upload_date = datetime.fromisoformat(str(raw_date)).strftime("%d %b %Y")
            except ValueError:
                upload_date = str(raw_date)
        else:
            upload_date = "Recent"

        raw_skills = resume_record["parsed_skills"]
        if raw_skills:
            skills_list = [s.strip() for s in str(raw_skills).split(",") if s.strip()]

    ranked_jobs = calculate_job_matches(skills_list, fetch_jobs())
    top_jobs = ranked_jobs[:3]
    best_match = ranked_jobs[0]["match_score"] if ranked_jobs else 0
    strength_score, strength_tips = calculate_resume_strength(skills_list, bool(resume_filename))

    return {
        "full_name": full_name,
        "avatar_url": avatar_url,
        "course_info": course_info,
        "resume_filename": resume_filename,
        "upload_date": upload_date,
        "skills_list": skills_list,
        "recommended_count": len(ranked_jobs),
        "applied_count": counts.get("applied", 0),
        "saved_count": counts.get("saved", 0),
        "best_match_score": best_match,
        "strength_score": strength_score,
        "strength_tips": strength_tips,
        "top_jobs": top_jobs,
        "ranked_jobs": ranked_jobs,
    }


def _build_career_bot_reply(message: str, ctx: dict) -> str:
    q = (message or "").strip().lower()
    name = ctx.get("full_name") or "Student"
    skills = ctx.get("skills_list") or []
    has_resume = bool(ctx.get("resume_filename"))
    best_match = ctx.get("best_match_score", 0)
    rec_count = ctx.get("recommended_count", 0)
    applied_count = ctx.get("applied_count", 0)
    saved_count = ctx.get("saved_count", 0)
    strength = ctx.get("strength_score", 20)
    top_jobs = ctx.get("top_jobs") or []

    # Compute missing skills from top recommended roles
    user_skill_set = {s.lower() for s in skills}
    missing_skills = []
    for job in top_jobs:
        for req_skill in (job.get("skills") or []):
            if req_skill.lower() not in user_skill_set and req_skill not in missing_skills:
                missing_skills.append(req_skill)

    if any(w in q for w in ["skill gap", "missing skill", "what should i learn", "improve skill"]):
        skills_text = ", ".join(skills) if skills else "None extracted yet"
        gap_text = ", ".join(missing_skills[:6]) if missing_skills else "Git, SQL, REST APIs, Cloud basics"
        return (
            f"Hi {name}, here is your current skill snapshot:\n"
            f"• Extracted Skills ({len(skills)}): {skills_text}\n"
            f"• High-Demand Skills to Add Next: {gap_text}\n"
            f"• Next Step: Build 1–2 practical projects using those skills, list them clearly on your resume, and re-upload under Upload / Update to boost your match score."
        )

    if any(w in q for w in ["resume", "strength", "ats", "cv"]):
        status_line = f"Uploaded ({ctx.get('resume_filename')})" if has_resume else "Not uploaded yet"
        return (
            f"Your current Resume Strength is {strength}% (Resume Status: {status_line}).\n"
            "To raise your resume score:\n"
            "• Use a clean, single-column PDF/DOCX layout with clear headings (Skills, Projects, Education, Internships).\n"
            "• Include measurable impact in projects (e.g., accuracy %, response time, users/records handled).\n"
            "• Keep core technical keywords (languages, frameworks, databases, tools) explicit rather than buried inside images."
        )

    if any(w in q for w in ["match", "job", "recommend", "apply", "save"]):
        top_names = ", ".join(f"{j.get('title')} ({j.get('match_score')}%)" for j in top_jobs[:3]) or "Browse Find Jobs"
        return (
            f"You currently have {rec_count} active job matches with a Best Match Score of {best_match}% "
            f"({applied_count} applied, {saved_count} saved).\n"
            f"• Top Roles Right Now: {top_names}\n"
            "• Tip: Open Find Jobs or Recommended Jobs, filter by skills you know, bookmark roles you want to target, and apply early."
        )

    if any(w in q for w in ["interview", "prepare", "prep", "aptitude", "coding"]):
        return (
            f"Placement Interview Prep Roadmap for {name}:\n"
            "1. Core Fundamentals: Revise OOP, data structures, DBMS/SQL queries, and your main project architecture end-to-end.\n"
            "2. Aptitude & Logical Reasoning: Practice timed quantitative, logical, and verbal questions daily.\n"
            "3. STAR Stories: Prepare 2–3 clear examples of challenges solved, teamwork, and debugging in your projects.\n"
            "4. Check Career Resources in the left sidebar for structured study links."
        )

    if any(w in q for w in ["portal", "feature", "how to use", "help", "alvas", "college"]):
        return (
            "Alva's College Student Career Portal Guide:\n"
            "• Dashboard: Track your resume status, extracted skills, resume strength, top matches, and saved/applied counts.\n"
            "• Upload / Update: Upload or refresh your resume so the portal extracts skills and calculates job match percentages.\n"
            "• Find Jobs & Recommended Jobs: Search openings, inspect skill alignment, and save or apply to roles.\n"
            "• Profile & Career Resources: Keep your student details updated and access placement preparation material."
        )

    skills_summary = ", ".join(skills[:6]) if skills else "no resume skills parsed yet"
    return (
        f"Hello {name}! I'm Alva AI, your Career & Placement Assistant for Alva's College.\n"
        f"Right now your profile shows {strength}% resume strength, {best_match}% best job match, and {skills_summary}.\n"
        "Ask me about:\n"
        "• Skill gaps & what to learn next\n"
        "• Improving your resume strength\n"
        "• Job recommendations & match scores\n"
        "• Technical & placement interview preparation"
    )


@app.route("/api/career-bot", methods=["POST"])
def career_bot():
    if "user_id" not in session:
        return jsonify({"ok": False, "reply": "Please sign in to chat with Alva AI."}), 401

    payload = request.get_json(silent=True) or {}
    user_message = (payload.get("message") or "").strip()
    if not user_message:
        return jsonify({"ok": False, "reply": "Please type a question first."}), 400

    ctx = _get_user_dashboard_context(session["user_id"])
    reply_text = _build_career_bot_reply(user_message, ctx)
    return jsonify({"ok": True, "reply": reply_text})


@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("auth.login"))


@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    ctx = _get_user_dashboard_context(session["user_id"])
    session["avatar_url"] = ctx["avatar_url"]
    session["course_info"] = ctx["course_info"]

    return render_template(
        "dashboard.html",
        full_name=ctx["full_name"],
        avatar_url=ctx["avatar_url"],
        course_info=ctx["course_info"],
        resume_filename=ctx["resume_filename"],
        upload_date=ctx["upload_date"],
        skills_list=ctx["skills_list"],
        recommended_count=ctx["recommended_count"],
        applied_count=ctx["applied_count"],
        saved_count=ctx["saved_count"],
        best_match_score=ctx["best_match_score"],
        strength_score=ctx["strength_score"],
        strength_tips=ctx["strength_tips"],
        top_jobs=ctx["top_jobs"],
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=os.environ.get("FLASK_DEBUG", "1") == "1")