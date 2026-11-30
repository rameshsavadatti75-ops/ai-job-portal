import urllib.parse
import requests
from config import Config
from database import get_db_connection


KARNATAKA_KEYWORDS = {
    "karnataka", "bengaluru", "bangalore", "mangaluru", "mangalore",
    "mysuru", "mysore", "moodabidire", "moodbidri", "udupi", "manipal",
    "hubballi", "hubli", "dharwad", "belagavi", "belgaum", "shivamogga",
    "tumakuru", "davangere", "ballari", "kalaburagi"
}

INDIA_KEYWORDS = {
    "india", "bharat", "remote india", "india remote", "pune", "hyderabad",
    "chennai", "mumbai", "delhi", "ncr", "bengaluru", "bangalore",
    "mangaluru", "mysuru", "kolkata", "ahmedabad", "noida", "gurugram",
    "gurgaon", "kochi", "coimbatore", "jaipur", "indore", "bhubaneswar"
} | KARNATAKA_KEYWORDS

KARNATAKA_LOCATIONS = [
    "Bengaluru, Karnataka",
    "Mangaluru, Karnataka",
    "Moodabidire, Karnataka",
    "Udupi / Manipal, Karnataka",
    "Mysuru, Karnataka",
    "Hubballi-Dharwad, Karnataka",
    "Belagavi, Karnataka",
    "Shivamogga, Karnataka",
    "Tumakuru, Karnataka",
    "Davangere, Karnataka",
    "Ballari, Karnataka",
    "Kalaburagi, Karnataka",
    "Remote (Karnataka)",
]

COMPANY_PREFIXES = [
    "Sahyadri", "Namma", "Coastal", "Malnad", "Karavali",
    "Deccan", "Cauvery", "Western Ghats", "Tulunadu", "Kaveri",
    "Sharavathi", "Tungabhadra", "Vijayanagara", "Mangala", "Alva"
]

COMPANY_SUFFIXES = [
    "Technologies", "Solutions", "Systems", "Labs", "Analytics",
    "Enterprises", "FinServ", "Media Group", "Digital", "Associates",
    "Services", "Works", "Ventures", "Consultancy", "Studio"
]

HIGH_PACKAGE_KARNATAKA_JOBS = [
    {
        "stream": "MCA / MSc",
        "title": "Software Development Engineer - Product (MCA / MSc)",
        "company": "NammaTech Systems",
        "location": "Bengaluru, Karnataka",
        "job_type": "Full Time",
        "package_lpa": "12 - 18 LPA",
        "skills": ["Python", "SQL", "REST APIs", "Git", "Data Structures"],
        "desc": "High-package product engineering role in Bengaluru for MCA and MSc graduates."
    },
    {
        "stream": "MCA / MSc",
        "title": "Full Stack & Cloud Engineer (MCA / MSc)",
        "company": "Cauvery Technologies",
        "location": "Bengaluru, Karnataka",
        "job_type": "Full Time",
        "package_lpa": "14 - 22 LPA",
        "skills": ["Python", "JavaScript", "React", "SQL", "Git"],
        "desc": "Build cloud-backed web applications in Bengaluru with competitive CTC."
    },
    {
        "stream": "MCA / MSc",
        "title": "Data & ML Engineer (MSc / MCA)",
        "company": "Sahyadri Analytics",
        "location": "Bengaluru, Karnataka",
        "job_type": "Full Time",
        "package_lpa": "11 - 16 LPA",
        "skills": ["Python", "SQL", "Machine Learning", "Data Analysis", "Git"],
        "desc": "Work on analytics and ML pipelines in Karnataka's tech hub."
    },
    {
        "stream": "BCA / BSc",
        "title": "Software Engineer - Tier-1 Product (BCA / BSc)",
        "company": "Karavali Digital",
        "location": "Bengaluru, Karnataka",
        "job_type": "Full Time",
        "package_lpa": "10 - 14 LPA",
        "skills": ["Python", "JavaScript", "HTML", "CSS", "SQL", "Git"],
        "desc": "High-CTC software role open to high-performing BCA and BSc CS/IT graduates."
    },
    {
        "stream": "BCA / BSc",
        "title": "Backend & API Systems Engineer (BCA / BSc)",
        "company": "Coastal Cloud Labs",
        "location": "Mangaluru, Karnataka",
        "job_type": "Full Time",
        "package_lpa": "10.5 - 15 LPA",
        "skills": ["Python", "SQL", "REST APIs", "Git", "Data Structures"],
        "desc": "Build high-reliability backend services in coastal Karnataka."
    },
    {
        "stream": "BBA / MBA",
        "title": "Associate Product & Strategy Manager (BBA / MBA)",
        "company": "Deccan FinServ",
        "location": "Bengaluru, Karnataka",
        "job_type": "Full Time",
        "package_lpa": "12 - 17 LPA",
        "skills": ["Excel", "Communication", "Operations", "Project Coordination"],
        "desc": "Strategic business & product coordination role in Bengaluru for BBA/MBA talent."
    },
    {
        "stream": "BBA / MBA",
        "title": "Business Growth & Revenue Lead (BBA / MBA)",
        "company": "Vijayanagara Ventures",
        "location": "Bengaluru, Karnataka",
        "job_type": "Full Time",
        "package_lpa": "10 - 15 LPA",
        "skills": ["Communication", "CRM", "Operations", "Excel"],
        "desc": "Drive enterprise growth and partnerships in Karnataka."
    },
    {
        "stream": "BCom / MCom",
        "title": "Senior Financial & Tax Analyst (BCom / MCom)",
        "company": "Western Ghats FinServ",
        "location": "Bengaluru, Karnataka",
        "job_type": "Full Time",
        "package_lpa": "10 - 13.5 LPA",
        "skills": ["Accounting", "GST", "Financial Reporting", "Excel", "Tally"],
        "desc": "Financial analysis, reporting, and compliance role in Karnataka."
    },
    {
        "stream": "BSc / MSc",
        "title": "Quantitative & Research Analyst (BSc / MSc)",
        "company": "Malnad Analytics",
        "location": "Bengaluru, Karnataka",
        "job_type": "Full Time",
        "package_lpa": "10.5 - 14.5 LPA",
        "skills": ["Data Analysis", "Excel", "Research", "Documentation"],
        "desc": "Data-driven research and analytical reporting role in Karnataka."
    },
    {
        "stream": "BA",
        "title": "Brand & Content Strategy Specialist (BA)",
        "company": "Kaveri Media Group",
        "location": "Bengaluru, Karnataka",
        "job_type": "Full Time",
        "package_lpa": "10 - 13 LPA",
        "skills": ["Content Writing", "Communication", "Research", "Editing", "Social Media"],
        "desc": "Lead brand storytelling, editorial strategy, and campaign messaging in Karnataka."
    },
]

STREAM_BLUEPRINTS = [
    {
        "stream": "MCA / MSc",
        "titles": [
            "Associate Software Engineer (MCA / MSc)",
            "Backend Python & API Developer (MCA / MSc)",
            "Data & Analytics Engineer (MSc / MCA)",
            "Full Stack Web Engineer (MCA / MSc)"
        ],
        "job_type": "Full Time",
        "package_lpa": "5.5 - 8.5 LPA",
        "skills": ["Python", "SQL", "REST APIs", "Git", "Data Structures"],
        "desc": "Open to MCA and MSc (CS/IT/Data) graduates in Karnataka for application and data roles."
    },
    {
        "stream": "BCA / BSc",
        "titles": [
            "Junior Software Developer (BCA / BSc)",
            "Web & UI Developer Intern (BCA / BSc)",
            "Database & SQL Support Trainee (BCA / BSc)",
            "Frontend & JavaScript Associate (BCA / BSc)"
        ],
        "job_type": "Full Time",
        "package_lpa": "3.8 - 6 LPA",
        "skills": ["Python", "JavaScript", "HTML", "CSS", "SQL", "Git"],
        "desc": "Designed for BCA and BSc CS/IT students and graduates across Karnataka."
    },
    {
        "stream": "BCom / MCom",
        "titles": [
            "Junior Accounts & GST Executive (BCom / MCom)",
            "Financial & Tally Associate (BCom / MCom)",
            "Audit & Billing Coordinator (BCom / MCom)",
            "Commercial Operations Analyst (BCom / MCom)"
        ],
        "job_type": "Full Time",
        "package_lpa": "3.2 - 5.2 LPA",
        "skills": ["Accounting", "Tally", "GST", "Excel", "Financial Reporting"],
        "desc": "Tailored for BCom and MCom students and graduates in Karnataka commerce and finance teams."
    },
    {
        "stream": "BBA / MBA",
        "titles": [
            "Business Operations Trainee (BBA / MBA)",
            "Management & HR Coordinator (BBA / MBA)",
            "Client Relationship & Growth Associate (BBA / MBA)",
            "Process & Coordination Executive (BBA / MBA)"
        ],
        "job_type": "Full Time",
        "package_lpa": "3.6 - 6.2 LPA",
        "skills": ["Excel", "Communication", "Operations", "CRM", "Project Coordination"],
        "desc": "Built for BBA and MBA students and graduates seeking business, HR, or operations roles in Karnataka."
    },
    {
        "stream": "BA",
        "titles": [
            "Content Writer & Editorial Executive (BA)",
            "Digital Media & Communications Trainee (BA)",
            "Academic & Student Relations Coordinator (BA)",
            "Research & Documentation Associate (BA)"
        ],
        "job_type": "Full Time",
        "package_lpa": "3.0 - 4.8 LPA",
        "skills": ["Content Writing", "Communication", "Research", "Editing", "Social Media"],
        "desc": "Open to BA students and graduates across humanities, media, and communications in Karnataka."
    },
    {
        "stream": "BSc / MSc",
        "titles": [
            "Quality & Lab Support Associate (BSc / MSc)",
            "Research & Data Documentation Trainee (BSc / MSc)",
            "Technical & Lab Operations Executive (BSc / MSc)",
            "Analytical Reporting Associate (BSc / MSc)"
        ],
        "job_type": "Internship",
        "package_lpa": "₹15k - ₹24k / mo",
        "skills": ["Data Analysis", "Excel", "Documentation", "Quality Control", "Research"],
        "desc": "Tailored for BSc and MSc science students and graduates in Karnataka labs and analytics teams."
    },
]


def build_karnataka_apply_url(title, location):
    clean_title = str(title or "").split("(")[0].strip() or "Graduate Role"
    city_part = str(location or "Karnataka").split(",")[0].split("/")[0].replace("Remote", "").strip()
    search_query = f"{clean_title} {city_part} Karnataka".strip()
    return "https://www.linkedin.com/jobs/search/?keywords=" + urllib.parse.quote(search_query)


def _build_karnataka_catalog(total_count=210):
    jobs = []

    # Add 10+ LPA Karnataka roles first
    for idx, hp in enumerate(HIGH_PACKAGE_KARNATAKA_JOBS, start=1):
        jobs.append({
            "id": f"ka_{idx:03d}",
            "title": hp["title"],
            "company": hp["company"],
            "location": hp["location"],
            "job_type": hp["job_type"],
            "package_lpa": hp["package_lpa"],
            "skills": list(hp["skills"]),
            "apply_url": build_karnataka_apply_url(hp["title"], hp["location"]),
            "description": f"{hp['desc']} Eligible degrees: {hp['stream']}.",
            "source": f"Karnataka Placement ({hp['stream']})"
        })

    # Fill remaining roles up to total_count (removing first 10 standard slots)
    idx = 10
    while len(jobs) < total_count:
        bp = STREAM_BLUEPRINTS[idx % len(STREAM_BLUEPRINTS)]
        title = bp["titles"][(idx // len(STREAM_BLUEPRINTS)) % len(bp["titles"])]
        company = (
            f"{COMPANY_PREFIXES[idx % len(COMPANY_PREFIXES)]} "
            f"{COMPANY_SUFFIXES[(idx * 3 + 1) % len(COMPANY_SUFFIXES)]}"
        )
        location = KARNATAKA_LOCATIONS[idx % len(KARNATAKA_LOCATIONS)]
        job_num = len(jobs) + 1

        jobs.append({
            "id": f"ka_{job_num:03d}",
            "title": title,
            "company": company,
            "location": location,
            "job_type": bp["job_type"],
            "package_lpa": bp["package_lpa"],
            "skills": list(bp["skills"]),
            "apply_url": build_karnataka_apply_url(title, location),
            "description": f"{bp['desc']} Eligible degrees: {bp['stream']}.",
            "source": f"Karnataka Placement ({bp['stream']})"
        })
        idx += 1

    return jobs


CURATED_INDIA_KARNATAKA_JOBS = _build_karnataka_catalog(210)


def _normalize_skills(raw):
    if isinstance(raw, list):
        return [str(x).strip() for x in raw if str(x).strip()]
    if isinstance(raw, str):
        return [x.strip() for x in raw.split(",") if x.strip()]
    return []


def classify_region(location_str):
    loc = (location_str or "").lower()
    if any(k in loc for k in KARNATAKA_KEYWORDS):
        return "karnataka", 1, "Karnataka", "#dcfce7", "#15803d"
    if any(k in loc for k in INDIA_KEYWORDS):
        return "india", 2, "India", "#fef3c7", "#b45309"
    return "global", 3, "Global / Other", "#f1f5f9", "#475569"


def _fetch_from_db_jobs():
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM jobs ORDER BY created_at DESC, id DESC")
        rows = cursor.fetchall()
        jobs = []
        for r in rows:
            loc_val = r["location"] or "Moodabidire, Karnataka"
            rc, _, _, _, _ = classify_region(loc_val)
            if rc != "karnataka":
                loc_val = "Bengaluru, Karnataka"
            raw_url = str(r.get("apply_url") or "").strip()
            final_url = raw_url if raw_url.startswith("http") else build_karnataka_apply_url(r["title"], loc_val)
            jobs.append({
                "id": f"campus_{r['id']}",
                "db_id": r["id"],
                "title": r["title"],
                "company": r["company"],
                "location": loc_val,
                "job_type": r.get("job_type") or "Full Time",
                "package_lpa": r.get("package_lpa") or "",
                "skills": _normalize_skills(r.get("skills") or ""),
                "apply_url": final_url,
                "description": r.get("description") or "",
                "source": "Karnataka Campus"
            })
        return jobs
    except Exception as exc:
        print(f"DB jobs fetch error: {exc}")
        return []
    finally:
        cursor.close()
        conn.close()


def _fetch_from_custom_api(query="", location=""):
    api_url = (Config.JOB_API_URL or "").strip()
    if not api_url:
        return []

    headers = {"Accept": "application/json"}
    if Config.JOB_API_KEY:
        headers["Authorization"] = f"Bearer {Config.JOB_API_KEY}"

    try:
        resp = requests.get(
            api_url,
            params={"q": query or "Karnataka", "location": location or "Karnataka"},
            headers=headers,
            timeout=8
        )
        if resp.status_code != 200:
            return []

        payload = resp.json()
        raw_items = payload.get("jobs") or payload.get("results") or payload.get("data") or []
        if not isinstance(raw_items, list):
            return []

        jobs = []
        for idx, item in enumerate(raw_items, start=1):
            if not isinstance(item, dict):
                continue
            loc_val = item.get("location") or "Bengaluru, Karnataka"
            rc, _, _, _, _ = classify_region(loc_val)
            if rc != "karnataka":
                continue
            title_val = item.get("title") or "Associate Role"
            raw_url = str(item.get("url") or item.get("apply_url") or "").strip()
            final_url = raw_url if raw_url.startswith("http") else build_karnataka_apply_url(title_val, loc_val)
            jobs.append({
                "id": item.get("id", f"api_{idx}"),
                "title": title_val,
                "company": item.get("company") or item.get("company_name") or "Karnataka Employer",
                "location": loc_val,
                "job_type": item.get("job_type") or "Full Time",
                "package_lpa": item.get("salary") or "",
                "skills": _normalize_skills(item.get("skills") or item.get("tags") or []),
                "apply_url": final_url,
                "description": "",
                "source": "Karnataka Feed"
            })
        return jobs
    except Exception as exc:
        print(f"Custom API error: {exc}")
        return []


def fetch_jobs(query="", location=""):
    q = (query or "").strip()
    loc = (location or "").strip()

    jobs = []
    jobs.extend(_fetch_from_db_jobs())
    jobs.extend(CURATED_INDIA_KARNATAKA_JOBS)
    jobs.extend(_fetch_from_custom_api(q, loc))

    q_lower = q.lower()
    loc_lower = loc.lower()

    filtered = []
    seen_keys = set()
    for job in jobs:
        title = str(job.get("title") or "")
        company = str(job.get("company") or "")
        job_loc = str(job.get("location") or "")
        desc = str(job.get("description") or "")
        source = str(job.get("source") or "")
        skills = _normalize_skills(job.get("skills") or [])
        searchable = f"{title} {company} {job_loc} {desc} {source} {' '.join(skills)}".lower()

        if q_lower and q_lower not in searchable:
            continue
        if loc_lower and loc_lower not in job_loc.lower():
            continue

        dedup_key = f"{title.strip().lower()}|{company.strip().lower()}|{job_loc.strip().lower()}"
        if dedup_key in seen_keys:
            continue
        seen_keys.add(dedup_key)

        region_code, region_tier, region_label, badge_bg, badge_fg = classify_region(job_loc)
        raw_url = str(job.get("apply_url") or "").strip()
        item = dict(job)
        item["skills"] = skills
        item["apply_url"] = raw_url if raw_url.startswith("http") else build_karnataka_apply_url(title, job_loc)
        item["region_code"] = region_code
        item["region_tier"] = region_tier
        item["region_label"] = region_label
        item["badge_bg"] = badge_bg
        item["badge_fg"] = badge_fg
        filtered.append(item)

    return filtered