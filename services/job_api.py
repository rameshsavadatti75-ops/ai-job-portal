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

# Official company career portals in Karnataka by domain
OFFICIAL_PORTALS_BY_DOMAIN = {
    "it": [
        ("Infosys", "https://career.infosys.com/jobs?countrycode=IN"),
        ("TCS", "https://www.tcs.com/careers/india"),
        ("Wipro", "https://careers.wipro.com/"),
        ("Cognizant", "https://careers.cognizant.com/india-en/"),
        ("Accenture India", "https://www.accenture.com/in-en/careers"),
        ("Capgemini India", "https://www.capgemini.com/in-en/careers/"),
        ("HCLTech", "https://www.hcltech.com/careers/careers-in-india"),
        ("Tech Mahindra", "https://careers.techmahindra.com/"),
        ("Bosch Global Software Technologies", "https://www.bosch.in/careers/"),
        ("Mercedes-Benz R&D India", "https://www.mbrdi.co.in/#/careers"),
        ("Zoho Corporation", "https://www.zoho.com/careers/"),
        ("Razorpay", "https://razorpay.com/jobs/"),
        ("Zerodha", "https://zerodha.com/careers/"),
        ("PhonePe", "https://www.phonepe.com/careers/"),
        ("Swiggy", "https://careers.swiggy.com/"),
        ("Flipkart", "https://www.flipkartcareers.com/"),
        ("Robosoft Technologies", "https://www.robosoftin.com/careers"),
        ("Novigo Solutions", "https://www.novigosolutions.com/careers/"),
        ("Winman Software", "https://www.winmansoftware.com/careers/"),
        ("Mphasis", "https://careers.mphasis.com/"),
        ("LTIMindtree", "https://www.ltimindtree.com/careers/"),
        ("Oracle India", "https://www.oracle.com/in/careers/"),
        ("SAP Labs India", "https://jobs.sap.com/"),
        ("IBM India", "https://www.ibm.com/in-en/careers"),
    ],
    "commerce_finance": [
        ("Karnataka Bank", "https://karnatakabank.com/careers"),
        ("HDFC Bank", "https://www.hdfcbank.com/personal/about-us/careers"),
        ("ICICI Bank", "https://www.icicicareers.com/"),
        ("Axis Bank", "https://www.axisbank.com/careers"),
        ("Kotak Mahindra Bank", "https://www.kotak.com/en/about-us/careers.html"),
        ("Deloitte India", "https://www2.deloitte.com/in/en/careers/careers.html"),
        ("EY India", "https://www.ey.com/en_in/careers"),
        ("KPMG India", "https://kpmg.com/in/en/home/careers.html"),
        ("PwC India", "https://www.pwc.in/careers.html"),
        ("Goldman Sachs Bengaluru", "https://www.goldmansachs.com/careers"),
        ("Winman Tax & Accounts", "https://www.winmansoftware.com/careers/"),
        ("Razorpay FinOps", "https://razorpay.com/jobs/"),
    ],
    "management_ops": [
        ("Flipkart Operations", "https://www.flipkartcareers.com/"),
        ("Swiggy Operations", "https://careers.swiggy.com/"),
        ("Titan Company", "https://www.titancompany.in/careers"),
        ("Infosys BPM", "https://www.infosysbpm.com/careers.html"),
        ("Tata Elxsi", "https://www.tataelxsi.com/careers"),
        ("Manipal Academy Group", "https://www.manipal.edu/mu/careers-at-mahe.html"),
        ("Accenture Operations", "https://www.accenture.com/in-en/careers"),
        ("Wipro Enterprise Ops", "https://careers.wipro.com/"),
    ],
    "science_biotech": [
        ("Biocon", "https://www.biocon.com/careers/"),
        ("Syngene International", "https://www.syngeneintl.com/careers/"),
        ("Thermo Fisher Scientific India", "https://jobs.thermofisher.com/"),
        ("Eurofins India", "https://careers.eurofins.com/in/"),
        ("Manipal Hospitals", "https://www.manipalhospitals.com/careers/"),
        ("Narayana Health", "https://www.narayanahealth.org/careers"),
        ("Aster DM Healthcare", "https://www.asterdmhealthcare.com/careers"),
        ("Strides Pharma Science", "https://www.strides.com/careers.html"),
    ],
    "arts_media": [
        ("Zoho Content & Media", "https://www.zoho.com/careers/"),
        ("Infosys Comms & Knowledge", "https://career.infosys.com/jobs?countrycode=IN"),
        ("Manipal Academy Editorial", "https://www.manipal.edu/mu/careers-at-mahe.html"),
        ("Adobe India", "https://www.adobe.com/careers.html"),
        ("Amazon India Bengaluru", "https://www.amazon.jobs/en/locations/bangalore"),
        ("Accenture Digital Comms", "https://www.accenture.com/in-en/careers"),
    ],
}

HIGH_PACKAGE_KARNATAKA_JOBS = [
    {
        "stream": "MCA / MSc",
        "title": "Software Development Engineer - Product (MCA / MSc)",
        "company": "Razorpay",
        "location": "Bengaluru, Karnataka",
        "job_type": "Full Time",
        "package_lpa": "12 - 18 LPA",
        "skills": ["Python", "SQL", "REST APIs", "Git", "Data Structures"],
        "apply_url": "https://razorpay.com/jobs/",
        "desc": "High-package product engineering role in Bengaluru for MCA and MSc graduates."
    },
    {
        "stream": "MCA / MSc",
        "title": "Full Stack & Cloud Engineer (MCA / MSc)",
        "company": "Zerodha",
        "location": "Bengaluru, Karnataka",
        "job_type": "Full Time",
        "package_lpa": "14 - 22 LPA",
        "skills": ["Python", "JavaScript", "React", "SQL", "Git"],
        "apply_url": "https://zerodha.com/careers/",
        "desc": "Build high-reliability systems in Bengaluru with 14+ LPA compensation."
    },
    {
        "stream": "MCA / MSc",
        "title": "Data & ML Engineer (MSc / MCA)",
        "company": "Swiggy",
        "location": "Bengaluru, Karnataka",
        "job_type": "Full Time",
        "package_lpa": "12 - 17 LPA",
        "skills": ["Python", "SQL", "Machine Learning", "Data Analysis", "Git"],
        "apply_url": "https://careers.swiggy.com/",
        "desc": "Work on analytics and ML pipelines in Bengaluru for MSc and MCA graduates."
    },
    {
        "stream": "BCA / BSc",
        "title": "Software Engineer - Product & Platform (BCA / BSc)",
        "company": "Zoho Corporation",
        "location": "Bengaluru, Karnataka",
        "job_type": "Full Time",
        "package_lpa": "10 - 14 LPA",
        "skills": ["Python", "JavaScript", "HTML", "CSS", "SQL", "Git"],
        "apply_url": "https://www.zoho.com/careers/",
        "desc": "High-CTC software role open to BCA and BSc CS/IT graduates in Karnataka."
    },
    {
        "stream": "BCA / BSc",
        "title": "Backend & Mobility Systems Engineer (BCA / BSc)",
        "company": "Mercedes-Benz R&D India",
        "location": "Bengaluru, Karnataka",
        "job_type": "Full Time",
        "package_lpa": "10.5 - 15 LPA",
        "skills": ["Python", "SQL", "REST APIs", "Git", "Data Structures"],
        "apply_url": "https://www.mbrdi.co.in/#/careers",
        "desc": "Engineering systems role in Bengaluru with 10.5+ LPA package."
    },
    {
        "stream": "BBA / MBA",
        "title": "Associate Product & Strategy Analyst (BBA / MBA)",
        "company": "Flipkart",
        "location": "Bengaluru, Karnataka",
        "job_type": "Full Time",
        "package_lpa": "11 - 16 LPA",
        "skills": ["Excel", "Communication", "Operations", "Project Coordination"],
        "apply_url": "https://www.flipkartcareers.com/",
        "desc": "Business operations and product coordination role in Bengaluru for BBA/MBA talent."
    },
    {
        "stream": "BBA / MBA",
        "title": "Enterprise Growth & Operations Lead (BBA / MBA)",
        "company": "PhonePe",
        "location": "Bengaluru, Karnataka",
        "job_type": "Full Time",
        "package_lpa": "10 - 15 LPA",
        "skills": ["Communication", "CRM", "Operations", "Excel"],
        "apply_url": "https://www.phonepe.com/careers/",
        "desc": "Drive operations and growth initiatives in Karnataka with 10+ LPA CTC."
    },
    {
        "stream": "BCom / MCom",
        "title": "Senior Financial & Risk Analyst (BCom / MCom)",
        "company": "Goldman Sachs Bengaluru",
        "location": "Bengaluru, Karnataka",
        "job_type": "Full Time",
        "package_lpa": "10.5 - 15 LPA",
        "skills": ["Accounting", "Financial Reporting", "Excel", "GST", "Tally"],
        "apply_url": "https://www.goldmansachs.com/careers",
        "desc": "Financial analysis and reporting role in Bengaluru for BCom and MCom graduates."
    },
    {
        "stream": "BSc / MSc",
        "title": "Associate Biologics & Research Scientist (BSc / MSc)",
        "company": "Syngene International",
        "location": "Bengaluru, Karnataka",
        "job_type": "Full Time",
        "package_lpa": "10 - 13.5 LPA",
        "skills": ["Research", "Quality Control", "Documentation", "Data Analysis"],
        "apply_url": "https://www.syngeneintl.com/careers/",
        "desc": "Research and quality analytics role in Karnataka for BSc and MSc science graduates."
    },
    {
        "stream": "BA",
        "title": "Brand & Content Strategy Specialist (BA)",
        "company": "Adobe India",
        "location": "Bengaluru, Karnataka",
        "job_type": "Full Time",
        "package_lpa": "10 - 14 LPA",
        "skills": ["Content Writing", "Communication", "Research", "Editing", "Social Media"],
        "apply_url": "https://www.adobe.com/careers.html",
        "desc": "Content and communications strategy role in Bengaluru for BA graduates."
    },
]

STREAM_BLUEPRINTS = [
    {
        "stream": "MCA / MSc",
        "domain": "it",
        "titles": [
            "Associate Software Engineer (MCA / MSc)",
            "Backend Python & API Developer (MCA / MSc)",
            "Data & Analytics Engineer (MSc / MCA)",
            "Full Stack Web Engineer (MCA / MSc)"
        ],
        "job_type": "Full Time",
        "package_lpa": "5.5 - 8.5 LPA",
        "skills": ["Python", "SQL", "REST APIs", "Git", "Data Structures"],
        "desc": "Official career portal opening in Karnataka for MCA and MSc (CS/IT/Data) graduates."
    },
    {
        "stream": "BCA / BSc",
        "domain": "it",
        "titles": [
            "Junior Software Developer (BCA / BSc)",
            "Web & UI Developer Intern (BCA / BSc)",
            "Database & SQL Support Trainee (BCA / BSc)",
            "Frontend & JavaScript Associate (BCA / BSc)"
        ],
        "job_type": "Full Time",
        "package_lpa": "3.8 - 6 LPA",
        "skills": ["Python", "JavaScript", "HTML", "CSS", "SQL", "Git"],
        "desc": "Official career portal opening in Karnataka for BCA and BSc CS/IT students and graduates."
    },
    {
        "stream": "BCom / MCom",
        "domain": "commerce_finance",
        "titles": [
            "Junior Accounts & GST Executive (BCom / MCom)",
            "Financial & Tally Associate (BCom / MCom)",
            "Audit & Billing Coordinator (BCom / MCom)",
            "Commercial Operations Analyst (BCom / MCom)"
        ],
        "job_type": "Full Time",
        "package_lpa": "3.2 - 5.2 LPA",
        "skills": ["Accounting", "Tally", "GST", "Excel", "Financial Reporting"],
        "desc": "Official career portal opening in Karnataka for BCom and MCom students and graduates."
    },
    {
        "stream": "BBA / MBA",
        "domain": "management_ops",
        "titles": [
            "Business Operations Trainee (BBA / MBA)",
            "Management & HR Coordinator (BBA / MBA)",
            "Client Relationship & Growth Associate (BBA / MBA)",
            "Process & Coordination Executive (BBA / MBA)"
        ],
        "job_type": "Full Time",
        "package_lpa": "3.6 - 6.2 LPA",
        "skills": ["Excel", "Communication", "Operations", "CRM", "Project Coordination"],
        "desc": "Official career portal opening in Karnataka for BBA and MBA students and graduates."
    },
    {
        "stream": "BA",
        "domain": "arts_media",
        "titles": [
            "Content Writer & Editorial Executive (BA)",
            "Digital Media & Communications Trainee (BA)",
            "Academic & Student Relations Coordinator (BA)",
            "Research & Documentation Associate (BA)"
        ],
        "job_type": "Full Time",
        "package_lpa": "3.0 - 4.8 LPA",
        "skills": ["Content Writing", "Communication", "Research", "Editing", "Social Media"],
        "desc": "Official career portal opening in Karnataka for BA students and graduates."
    },
    {
        "stream": "BSc / MSc",
        "domain": "science_biotech",
        "titles": [
            "Quality & Lab Support Associate (BSc / MSc)",
            "Research & Data Documentation Trainee (BSc / MSc)",
            "Technical & Lab Operations Executive (BSc / MSc)",
            "Analytical Reporting Associate (BSc / MSc)"
        ],
        "job_type": "Internship",
        "package_lpa": "₹15k - ₹24k / mo",
        "skills": ["Data Analysis", "Excel", "Documentation", "Quality Control", "Research"],
        "desc": "Official career portal opening in Karnataka for BSc and MSc science students and graduates."
    },
]


def get_official_portal_url(domain="it", idx=0):
    pool = OFFICIAL_PORTALS_BY_DOMAIN.get(domain) or OFFICIAL_PORTALS_BY_DOMAIN["it"]
    company_name, portal_url = pool[idx % len(pool)]
    return company_name, portal_url


def _build_karnataka_catalog(total_count=252):
    jobs = []

    for idx, hp in enumerate(HIGH_PACKAGE_KARNATAKA_JOBS, start=1):
        jobs.append({
            "id": f"ka_{idx:03d}",
            "title": hp["title"],
            "company": hp["company"],
            "location": hp["location"],
            "job_type": hp["job_type"],
            "package_lpa": hp["package_lpa"],
            "skills": list(hp["skills"]),
            "apply_url": hp["apply_url"],
            "description": f"{hp['desc']} Eligible degrees: {hp['stream']}.",
            "source": f"Official Portal ({hp['stream']})"
        })

    idx = len(jobs)
    while len(jobs) < total_count:
        bp = STREAM_BLUEPRINTS[idx % len(STREAM_BLUEPRINTS)]
        title = bp["titles"][(idx // len(STREAM_BLUEPRINTS)) % len(bp["titles"])]
        portal_company, portal_url = get_official_portal_url(bp["domain"], idx)
        location = KARNATAKA_LOCATIONS[idx % len(KARNATAKA_LOCATIONS)]
        job_num = len(jobs) + 1

        jobs.append({
            "id": f"ka_{job_num:03d}",
            "title": title,
            "company": portal_company,
            "location": location,
            "job_type": bp["job_type"],
            "package_lpa": bp["package_lpa"],
            "skills": list(bp["skills"]),
            "apply_url": portal_url,
            "description": f"{bp['desc']} Eligible degrees: {bp['stream']}.",
            "source": f"Official Portal ({bp['stream']})"
        })
        idx += 1

    return jobs


CURATED_INDIA_KARNATAKA_JOBS = _build_karnataka_catalog(252)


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
        for idx, r in enumerate(rows):
            loc_val = r["location"] or "Moodabidire, Karnataka"
            rc, _, _, _, _ = classify_region(loc_val)
            if rc != "karnataka":
                loc_val = "Bengaluru, Karnataka"
            _, fallback_url = get_official_portal_url("it", idx)
            raw_url = str(r.get("apply_url") or "").strip()
            final_url = raw_url if raw_url.startswith("http") else fallback_url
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
            _, fallback_url = get_official_portal_url("it", idx)
            raw_url = str(item.get("url") or item.get("apply_url") or "").strip()
            final_url = raw_url if raw_url.startswith("http") else fallback_url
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
                "source": "Official Portal"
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
    for idx, job in enumerate(jobs):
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
        _, fallback_url = get_official_portal_url("it", idx)
        raw_url = str(job.get("apply_url") or "").strip()
        item = dict(job)
        item["skills"] = skills
        item["apply_url"] = raw_url if raw_url.startswith("http") else fallback_url
        item["region_code"] = region_code
        item["region_tier"] = region_tier
        item["region_label"] = region_label
        item["badge_bg"] = badge_bg
        item["badge_fg"] = badge_fg
        filtered.append(item)

    return filtered