import os
from datetime import datetime
import requests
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


def _build_local_career_reply(message: str, ctx: dict) -> str:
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

    user_skill_set = {s.lower() for s in skills}
    missing_skills = []
    for job in top_jobs:
        for req_skill in (job.get("skills") or []):
            if req_skill.lower() not in user_skill_set and req_skill not in missing_skills:
                missing_skills.append(req_skill)

    if any(w in q for w in ["skill gap", "missing skill", "what should i learn", "improve skill", "roadmap"]):
        skills_text = ", ".join(skills) if skills else "None extracted yet"
        gap_text = ", ".join(missing_skills[:6]) if missing_skills else "Git, SQL, REST APIs, Cloud basics"
        return (
            f"🎯 Skill Gap & Growth Plan for {name}:\n"
            f"• Current Skills ({len(skills)}): {skills_text}\n"
            f"• High-Demand Skills to Add: {gap_text}\n"
            f"• Action Plan: Build 1–2 real projects demonstrating those skills, add live/GitHub links to your resume, and re-upload under Upload / Update."
        )

    if any(w in q for w in ["resume", "strength", "ats", "cv"]):
        status_line = f"Uploaded ({ctx.get('resume_filename')})" if has_resume else "Not uploaded yet"
        return (
            f"📄 Resume & ATS Review ({strength}% Strength • {status_line}):\n"
            "• Structure: Keep a clean single-column layout with clear Education, Skills, Projects, and Experience sections.\n"
            "• Metrics: Quantify outcomes in every project (users, accuracy %, speedups, or APIs built).\n"
            "• Keywords: Match exact role keywords (Python, SQL, Flask/PHP, Git, REST APIs) so skill matching scores higher."
        )

    if any(w in q for w in ["match", "job", "recommend", "apply", "save", "placement", "drive", "company"]):
        top_names = ", ".join(f"{j.get('title')} at {j.get('company')} ({j.get('match_score')}%)" for j in top_jobs[:3]) or "Browse Find Jobs"
        return (
            f"💼 Placement & Job Match Summary ({rec_count} roles • Best Match: {best_match}%):\n"
            f"• Top Matches: {top_names}\n"
            f"• Tracked Activity: {applied_count} Applied • {saved_count} Saved\n"
            "• Tip: Prioritize roles with 60%+ match first, save target companies, and use Apply & Open Link to track every application."
        )

    if any(w in q for w in ["interview", "prepare", "prep", "aptitude", "coding", "hr", "round"]):
        return (
            f"🎤 Placement Interview Playbook for {name}:\n"
            "• Technical Round: Master core fundamentals (OOP, DBMS/SQL, data structures, networking) and explain every line of your main project.\n"
            "• Coding & Aptitude: Practice timed logical reasoning, quantitative aptitude, and standard array/string/SQL problems.\n"
            "• HR & Behavioral: Prepare crisp answers for 'Tell me about yourself', strengths/weaknesses, and why you want the role."
        )

    if any(w in q for w in ["portal", "feature", "how to use", "help", "alvas", "college", "dashboard"]):
        return (
            "🏫 Alva's College Student Career Portal Guide:\n"
            "• Dashboard: View live match counts, resume strength, extracted skills, and top recommendations.\n"
            "• Upload / Update: Upload your latest resume to refresh parsed skills and job match percentages.\n"
            "• Find Jobs & Recommended Jobs: Filter by location/region, match %, and role type, then save or apply.\n"
            "• Profile & Career Resources: Manage student details and access placement prep guides."
        )

    skills_summary = ", ".join(skills[:6]) if skills else "no resume skills extracted yet"
    return (
        f"🤖 Hi {name}! I'm Alva AI — your placement & career assistant for Alva's College.\n"
        f"Your profile currently has {strength}% resume strength, {best_match}% best job match, and {skills_summary}.\n"
        "Ask me anything about jobs, placements, skills, resumes, projects, or interviews!"
    )


def _call_llm_career_bot(message: str, history: list, ctx: dict) -> str | None:
    top_jobs_summary = "; ".join(
        f"{j.get('title')} @ {j.get('company')} ({j.get('location')}, {j.get('match_score')}% match)"
        for j in (ctx.get("top_jobs") or [])[:5]
    ) or "General campus & entry-level roles"

    system_prompt = (
        "You are Alva AI, an intelligent career, placement, job-search, resume, skill-building, and interview assistant "
        "for Alva's College Student Career Portal (Moodubidire, Karnataka, India). "
        "Give clear, structured, practical, encouraging answers tailored to students and placement preparation. "
        f"Student context: Name={ctx.get('full_name')}, Course={ctx.get('course_info')}, "
        f"ResumeUploaded={bool(ctx.get('resume_filename'))}, ResumeStrength={ctx.get('strength_score')}%, "
        f"ExtractedSkills={', '.join(ctx.get('skills_list') or []) or 'None yet'}, "
        f"BestMatchScore={ctx.get('best_match_score')}%, Applied={ctx.get('applied_count')}, Saved={ctx.get('saved_count')}, "
        f"TopJobs={top_jobs_summary}."
    )

    clean_history = []
    for item in (history or [])[-8:]:
        role = item.get("role")
        content = (item.get("content") or "").strip()
        if role in ("user", "assistant") and content:
            clean_history.append({"role": role, "content": content[:800]})

    # 1. Gemini API if GEMINI_API_KEY is set
    gemini_key = (os.environ.get("GEMINI_API_KEY") or "").strip()
    if gemini_key:
        try:
            contents = []
            for h in clean_history:
                g_role = "model" if h["role"] == "assistant" else "user"
                contents.append({"role": g_role, "parts": [{"text": h["content"]}]})
            contents.append({"role": "user", "parts": [{"text": message}]})

            resp = requests.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={gemini_key}",
                json={
                    "system_instruction": {"parts": [{"text": system_prompt}]},
                    "contents": contents,
                    "generationConfig": {"temperature": 0.6, "maxOutputTokens": 700},
                },
                timeout=20,
            )
            if resp.status_code == 200:
                data = resp.json()
                candidates = data.get("candidates") or []
                if candidates:
                    parts = ((candidates[0].get("content") or {}).get("parts")) or []
                    text = "".join(p.get("text", "") for p in parts).strip()
                    if text:
                        return text
        except Exception:
            pass

    # 2. Groq or OpenAI-compatible API if GROQ_API_KEY or OPENAI_API_KEY is set
    groq_key = (os.environ.get("GROQ_API_KEY") or "").strip()
    openai_key = (os.environ.get("OPENAI_API_KEY") or "").strip()

    if groq_key or openai_key:
        endpoint = (
            "https://api.groq.com/openai/v1/chat/completions"
            if groq_key
            else "https://api.openai.com/v1/chat/completions"
        )
        model = "llama-3.3-70b-versatile" if groq_key else "gpt-4o-mini"
        api_key = groq_key or openai_key
        msgs = [{"role": "system", "content": system_prompt}] + clean_history + [{"role": "user", "content": message}]
        try:
            resp = requests.post(
                endpoint,
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                json={"model": model, "messages": msgs, "temperature": 0.6, "max_tokens": 700},
                timeout=20,
            )
            if resp.status_code == 200:
                data = resp.json()
                choices = data.get("choices") or []
                if choices:
                    text = ((choices[0].get("message") or {}).get("content") or "").strip()
                    if text:
                        return text
        except Exception:
            pass

    return None


@app.route("/api/career-bot", methods=["POST"])
def career_bot():
    if "user_id" not in session:
        return jsonify({"ok": False, "reply": "Please sign in to chat with Alva AI."}), 401

    payload = request.get_json(silent=True) or {}
    user_message = (payload.get("message") or "").strip()
    history = payload.get("history") or []
    if not user_message:
        return jsonify({"ok": False, "reply": "Please type a question first."}), 400

    ctx = _get_user_dashboard_context(session["user_id"])
    llm_reply = _call_llm_career_bot(user_message, history, ctx)
    reply_text = llm_reply or _build_local_career_reply(user_message, ctx)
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