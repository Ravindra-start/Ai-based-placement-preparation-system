"""
services/personalization_service.py
--------------------------------------
Phase 5 — Personalised Preparation Plan

Combines:
  - Resume-extracted skills (Phase 3)
  - Skill gap for the student's target job role (Phase 3)
  - Weak topics from placement assessment history (Phase 4)

...to generate a prioritised list of preparation items and a simple
7-day weekly study plan.

PRIORITY RULES (rule-based, NOT machine learning):
  HIGH   (+2 points each):
    - A required role skill is missing from the resume
    - An assessment topic is weak (score < WEAK_TOPIC_THRESHOLD)
  MEDIUM (+1 point each):
    - Required skill present but only partial evidence (future extension)
    Currently: a required skill is missing (same as HIGH by default;
    differentiated when skill has related evidence — not yet implemented)
  LOW    (0 points):
    - A required skill is already in the resume
    - An assessment topic has strong performance

The numeric score is used only to rank items.
It is NOT described as a prediction, probability, or ML output.

Each preparation item has:
  area         : str  — skill name or topic name
  kind         : str  — 'skill' | 'topic'
  priority     : str  — 'HIGH' | 'MEDIUM' | 'LOW'
  score        : int  — numeric rank (higher = more urgent)
  reason       : str  — plain-English explanation
  action       : str  — suggested preparation step
  category     : str  — assessment category (topics only)
  percentage   : float | None  — topic score % (topics only)
"""

from services.assessment_service import WEAK_TOPIC_THRESHOLD, TOPIC_SUGGESTIONS
from services.recommendation_service import LEARNING_SUGGESTIONS

_DEFAULT_SKILL_ACTION  = "Search for free tutorials on YouTube or GeeksforGeeks to get started."
_DEFAULT_TOPIC_ACTION  = "Review study materials on this topic and attempt more practice questions."

# ---------------------------------------------------------------------------
# Skill-to-action mapping (short, practical advice)
# ---------------------------------------------------------------------------
SKILL_ACTIONS = {
    "Java":            "Revise Core Java — OOP, exception handling, collections and basic I/O.",
    "Python":          "Practice functions, data structures, file handling and problem-solving.",
    "C":               "Revise pointers, memory management and common C programs.",
    "C++":             "Study STL containers and algorithms; solve problems on Codeforces.",
    "HTML":            "Practice semantic structure, forms and responsive page basics.",
    "CSS":             "Practice selectors, box model, flexbox and responsive styling.",
    "JavaScript":      "Practice DOM manipulation, events and ES6 features.",
    "SQL":             "Practice SELECT, WHERE, JOIN, GROUP BY and aggregate queries.",
    "MySQL":           "Install MySQL Workbench and replicate small schemas; run queries locally.",
    "Git":             "Practice repositories, commits, branches and pull requests.",
    "Bootstrap":       "Rebuild a sample UI using Bootstrap 5 grid and component system.",
    "React":           "Build a small React app (Todo or weather app) using the official docs.",
    "Node.js":         "Build a simple REST API with Express.js following the Node.js docs.",
    "PHP":             "Build a basic CRUD app; revise PHP basics on W3Schools.",
    "Laravel":         "Follow the official Laravel 'Getting Started' guide at laravel.com.",
    "Data Structures": "Practice arrays, linked lists, stacks, queues, searching and sorting.",
    "OOP":             "Understand Encapsulation, Inheritance, Polymorphism and Abstraction.",
    "Machine Learning":"Start with Andrew Ng's ML Specialization on Coursera (audit free).",
    "Flask":           "Build a simple Flask CRUD app using the official Flask Quickstart.",
    "Django":          "Complete the official Django tutorial (Polls app) at djangoproject.com.",
    "Excel":           "Learn VLOOKUP, Pivot Tables and basic formulas via Excel Easy.",
    "Statistics":      "Revise mean, median, standard deviation; Khan Academy Statistics.",
    "MongoDB":         "Try MongoDB University's free M001 Introduction to MongoDB course.",
    "Linux":           "Practice shell commands; OverTheWire Bandit is a good Linux exercise.",
    "Docker":          "Follow the official Docker 'Get Started' guide at docs.docker.com.",
    "TypeScript":      "Complete the TypeScript Handbook at typescriptlang.org/docs.",
    "Spring":          "Build a REST API with Spring Boot; start at spring.io/quickstart.",
    "AWS":             "Enrol in AWS Cloud Practitioner Essentials (free on AWS Skill Builder).",
    "REST API":        "Learn REST principles and test APIs with Postman; build a CRUD API.",
}


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def build_preparation_plan(detected_skills, role_data, weak_topics):
    """
    Generate a prioritised preparation plan from real student data.

    Args:
        detected_skills : list[str] — canonical skill names from resume analyzer
        role_data       : dict — output of get_skill_gap_for_role(), or None
        weak_topics     : list[dict] — from preparation_model.get_weak_topics_for_user()
                          Each dict has: {category, topic, correct, total, percentage}

    Returns:
        dict:
            priorities   : list[dict] — sorted HIGH → MEDIUM → LOW
            weekly_plan  : list[dict] — 7 simple day entries
            has_role     : bool
            has_resume   : bool
            has_attempts : bool
            match_pct    : float | None
            role_name    : str | None
            matched_skills : list[str]
            missing_skills : list[str]
    """
    items = []
    detected_set = set(s.lower() for s in detected_skills)

    has_resume   = bool(detected_skills)
    has_role     = role_data is not None
    has_attempts = bool(weak_topics)

    match_pct      = role_data["match_percentage"]  if role_data else None
    role_name      = role_data["role_name"]         if role_data else None
    matched_skills = role_data["matched_skills"]    if role_data else []
    missing_skills = role_data["missing_skills"]    if role_data else []

    # ------------------------------------------------------------------
    # 1. Skill-based items (from role skill gap)
    # ------------------------------------------------------------------
    if role_data:
        for skill in missing_skills:
            action = SKILL_ACTIONS.get(skill, _DEFAULT_SKILL_ACTION)
            items.append({
                "area":       skill,
                "kind":       "skill",
                "priority":   "HIGH",
                "score":      2,
                "reason":     f"Required for {role_name} and not found in your resume.",
                "action":     action,
                "category":   None,
                "percentage": None,
            })

        for skill in matched_skills:
            action = SKILL_ACTIONS.get(skill, _DEFAULT_SKILL_ACTION)
            items.append({
                "area":       skill,
                "kind":       "skill",
                "priority":   "LOW",
                "score":      0,
                "reason":     f"Already present in your resume for {role_name}.",
                "action":     f"Continue revision. {action}",
                "category":   None,
                "percentage": None,
            })

    # ------------------------------------------------------------------
    # 2. Assessment-based items (weak topics)
    # ------------------------------------------------------------------
    seen_topics = set()
    for wt in weak_topics:
        topic = wt["topic"]
        pct   = float(wt["percentage"])
        cat   = wt["category"]
        key   = (cat, topic)
        if key in seen_topics:
            continue
        seen_topics.add(key)

        suggestion = TOPIC_SUGGESTIONS.get(topic, _DEFAULT_TOPIC_ACTION)

        # Check if this topic overlaps with an already HIGH skill item
        # and boost its score so it stays near the top of HIGH list
        overlap_score = 2
        # Topics that map to a known skill name and that skill is missing → score 3
        # (both skill gap AND weak assessment → highest urgency)
        topic_as_skill = topic.replace("/", " ").strip()
        if role_data and any(topic_as_skill.lower() == s.lower() for s in missing_skills):
            overlap_score = 3

        items.append({
            "area":       topic,
            "kind":       "topic",
            "priority":   "HIGH",
            "score":      overlap_score,
            "reason":     (
                f"Scored {pct}% in {cat} — {topic} is below the "
                f"{WEAK_TOPIC_THRESHOLD}% improvement threshold."
            ),
            "action":     suggestion,
            "category":   cat,
            "percentage": pct,
        })

    # ------------------------------------------------------------------
    # 3. Sort: HIGH first (by score desc within HIGH), then MEDIUM, LOW
    # ------------------------------------------------------------------
    priority_order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    items.sort(key=lambda x: (priority_order[x["priority"]], -x["score"]))

    # ------------------------------------------------------------------
    # 4. Build a simple 7-day weekly plan from HIGH priority items
    # ------------------------------------------------------------------
    weekly_plan = _build_weekly_plan(items)

    return {
        "priorities":     items,
        "weekly_plan":    weekly_plan,
        "has_role":       has_role,
        "has_resume":     has_resume,
        "has_attempts":   has_attempts,
        "match_pct":      match_pct,
        "role_name":      role_name,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
    }


def _build_weekly_plan(items):
    """
    Build a simple 7-day preparation plan from HIGH-priority items.

    Rules:
    - Days 1–5: Assign the top HIGH-priority items (one per day).
    - Day 6: "Practice full-length placement assessment."
    - Day 7: "Review all weak areas and revise notes."
    - If fewer than 5 HIGH items exist, fill remaining days with
      top MEDIUM items, then LOW items.
    - Never fabricate progress or completion status.

    Returns:
        list of 7 dicts: [{day: int, label: str, area: str, tip: str}, ...]
    """
    high_items   = [i for i in items if i["priority"] == "HIGH"]
    medium_items = [i for i in items if i["priority"] == "MEDIUM"]
    low_items    = [i for i in items if i["priority"] == "LOW"]

    pool = high_items + medium_items + low_items
    plan = []

    for day_num in range(1, 6):
        idx = day_num - 1
        if idx < len(pool):
            item = pool[idx]
            area = item["area"]
            if item["kind"] == "topic":
                label = f"{item['category']} — {area}"
            else:
                label = area
            plan.append({
                "day":   day_num,
                "label": label,
                "area":  area,
                "tip":   item["action"],
            })
        else:
            plan.append({
                "day":   day_num,
                "label": "General revision",
                "area":  "General",
                "tip":   "Review your notes and attempt practice problems.",
            })

    plan.append({
        "day":   6,
        "label": "Practice Assessment",
        "area":  "Assessment",
        "tip":   "Take a full-length placement assessment to track progress.",
    })
    plan.append({
        "day":   7,
        "label": "Review Weak Areas",
        "area":  "Review",
        "tip":   "Re-read notes on weak topics and redo missed practice questions.",
    })

    return plan
