import re

try:
    import spacy
    try:
        _NLP = spacy.load("en_core_web_sm")
    except Exception:
        _NLP = None
except Exception:
    _NLP = None

SKILL_CATALOG = {
    # Programming & Web
    "python": "Python",
    "java": "Java",
    "javascript": "JavaScript",
    "typescript": "TypeScript",
    "c": "C",
    "c++": "C++",
    "c#": "C#",
    "php": "PHP",
    "r": "R",
    "html": "HTML",
    "html5": "HTML",
    "css": "CSS",
    "css3": "CSS",
    "bootstrap": "Bootstrap",
    "tailwind": "Tailwind CSS",
    "react": "React",
    "angular": "Angular",
    "vue": "Vue.js",
    "node.js": "Node.js",
    "nodejs": "Node.js",
    "flask": "Flask",
    "django": "Django",
    "fastapi": "FastAPI",
    "rest api": "REST APIs",
    "rest apis": "REST APIs",
    "data structures": "Data Structures",

    # Databases, Data & Cloud
    "sql": "SQL",
    "mysql": "MySQL",
    "sqlite": "SQLite",
    "postgresql": "PostgreSQL",
    "mongodb": "MongoDB",
    "git": "Git",
    "github": "GitHub",
    "docker": "Docker",
    "aws": "AWS",
    "cloud computing": "Cloud Computing",
    "data analysis": "Data Analysis",
    "data analytics": "Data Analytics",
    "pandas": "Pandas",
    "numpy": "NumPy",
    "excel": "Excel",
    "power bi": "Power BI",
    "tableau": "Tableau",
    "machine learning": "Machine Learning",
    "nlp": "NLP",
    "spacy": "spaCy",

    # Commerce, Finance, Management, Arts & Science
    "accounting": "Accounting",
    "tally": "Tally",
    "gst": "GST",
    "financial reporting": "Financial Reporting",
    "operations": "Operations",
    "crm": "CRM",
    "project coordination": "Project Coordination",
    "content writing": "Content Writing",
    "research": "Research",
    "editing": "Editing",
    "social media": "Social Media",
    "documentation": "Documentation",
    "quality control": "Quality Control",

    # Core Employability
    "problem solving": "Problem Solving",
    "communication": "Communication",
    "teamwork": "Teamwork",
    "team work": "Teamwork",
    "leadership": "Leadership",
}

CATEGORY_MAP = {
    "Programming & Web": {
        "Python", "Java", "JavaScript", "TypeScript", "C", "C++", "C#", "PHP", "R",
        "HTML", "CSS", "Bootstrap", "Tailwind CSS", "React", "Angular", "Vue.js",
        "Node.js", "Flask", "Django", "FastAPI", "REST APIs", "Data Structures"
    },
    "Data, Databases & Cloud": {
        "SQL", "MySQL", "SQLite", "PostgreSQL", "MongoDB", "Git", "GitHub", "Docker",
        "AWS", "Cloud Computing", "Data Analysis", "Data Analytics", "Pandas", "NumPy",
        "Excel", "Power BI", "Tableau", "Machine Learning", "NLP", "spaCy"
    },
    "Commerce, Operations & Domain": {
        "Accounting", "Tally", "GST", "Financial Reporting", "Operations", "CRM",
        "Project Coordination", "Content Writing", "Research", "Editing", "Social Media",
        "Documentation", "Quality Control"
    },
    "Core Workplace Skills": {
        "Problem Solving", "Communication", "Teamwork", "Leadership"
    },
}


def extract_skills(text):
    if not text or not str(text).strip():
        return []

    cleaned = re.sub(r"\s+", " ", str(text).lower())
    found = []
    seen = set()

    for token, label in SKILL_CATALOG.items():
        pattern = r"(?<![a-z0-9+#])" + re.escape(token) + r"(?![a-z0-9+#])"
        if re.search(pattern, cleaned) and label.lower() not in seen:
            seen.add(label.lower())
            found.append(label)

    if _NLP is not None:
        doc = _NLP(str(text)[:25000])
        for chunk in doc.noun_chunks:
            candidate = chunk.text.strip().lower()
            if candidate in SKILL_CATALOG:
                label = SKILL_CATALOG[candidate]
                if label.lower() not in seen:
                    seen.add(label.lower())
                    found.append(label)

    return found


def analyze_resume_ai(text, skills=None):
    raw_text = str(text or "")
    words = re.findall(r"[A-Za-z0-9+#.-]+", raw_text)
    word_count = len(words)
    detected_skills = skills if skills is not None else extract_skills(raw_text)

    grouped_skills = {cat: [] for cat in CATEGORY_MAP}
    for sk in detected_skills:
        placed = False
        for cat, members in CATEGORY_MAP.items():
            if sk in members:
                grouped_skills[cat].append(sk)
                placed = True
                break
        if not placed:
            grouped_skills["Core Workplace Skills"].append(sk)

    has_email = bool(re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", raw_text))
    has_phone = bool(re.search(r"(?:\+?\d[\d\s\-]{8,13}\d)", raw_text))
    has_links = bool(re.search(r"(?:https?://|github\.com|linkedin\.com)", raw_text, re.I))
    has_education = bool(re.search(
        r"\b(?:education|degree|bca|mca|bsc|msc|bcom|mcom|bba|mba|ba|pu|sslc|college|university)\b",
        raw_text, re.I
    ))
    has_projects = bool(re.search(
        r"\b(?:project|projects|internship|intern|experience|built|developed|implemented|managed)\b",
        raw_text, re.I
    ))
    has_metrics = bool(re.search(r"\b\d+(?:\.\d+)?\s*(?:%|x|\+|lpa|k|users|records|rows)\b", raw_text, re.I))

    score = 20
    if word_count >= 120:
        score += 15
    elif word_count >= 50:
        score += 8
    if has_email and has_phone:
        score += 10
    if has_links:
        score += 10
    if has_education:
        score += 10
    if has_projects:
        score += 15
    if has_metrics:
        score += 10
    score += min(10, len(detected_skills) * 2)
    ats_score = min(99, max(25, score))

    strengths = []
    improvements = []

    if has_projects:
        strengths.append("Projects or hands-on experience sections detected.")
    else:
        improvements.append("Add a dedicated Projects or Internship section showing real work.")

    if has_education:
        strengths.append("Academic / degree background clearly present.")
    else:
        improvements.append("Include your degree, stream (MCA, MSc, BCA, BBA, BCom, BA, BSc), and graduation year.")

    if has_links:
        strengths.append("Profile or portfolio/GitHub/LinkedIn links included.")
    else:
        improvements.append("Add GitHub, LinkedIn, or portfolio links so recruiters can verify your work.")

    if has_metrics:
        strengths.append("Quantified outcomes or numbers found in your resume.")
    else:
        improvements.append("Add measurable numbers (accuracy %, speedups, users, or records handled) to project bullets.")

    if not (has_email and has_phone):
        improvements.append("Ensure both a professional email address and phone number are clearly visible at the top.")

    if len(detected_skills) < 4:
        improvements.append("List specific tool and domain keywords explicitly (e.g., Python, SQL, Excel, Tally, Git).")

    if not strengths:
        strengths.append("Readable text extracted from resume document.")
    if not improvements:
        improvements.append("Strong baseline structure — tailor keywords to each Karnataka role before applying.")

    return {
        "ats_score": ats_score,
        "word_count": word_count,
        "skill_count": len(detected_skills),
        "grouped_skills": {k: v for k, v in grouped_skills.items() if v},
        "strengths": strengths,
        "improvements": improvements,
    }