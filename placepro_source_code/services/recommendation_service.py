"""
services/recommendation_service.py
------------------------------------
Phase 3 — Job Recommendation + Skill Gap

Compares a student's detected skills against predefined job role requirements
and returns a skill match percentage for each role.

NOTE: "match_percentage" is the overlap between detected skills and required
skills for a role. It is NOT a hiring probability or selection guarantee.
"""

from models.job_model import get_all_roles, get_role_skills


# ---------------------------------------------------------------------------
# Learning suggestions (one short tip per canonical skill)
# ---------------------------------------------------------------------------
LEARNING_SUGGESTIONS = {
    "Java":            "Practice Core Java basics on W3Schools, then try HackerRank Java track.",
    "Python":          "Complete 'Python for Everybody' on Coursera or use freeCodeCamp Python tutorials.",
    "C":               "Revise pointers and memory management; practice on GeeksforGeeks C track.",
    "C++":             "Study STL containers and algorithms; solve problems on Codeforces.",
    "HTML":            "Build small static pages; MDN Web Docs has a great free HTML guide.",
    "CSS":             "Learn Flexbox and Grid on CSS-Tricks or freeCodeCamp CSS course.",
    "JavaScript":      "Complete JavaScript30 (30 free mini-projects) by Wes Bos.",
    "SQL":             "Practice SELECT, JOIN, GROUP BY on SQLZoo or Mode Analytics SQL Tutorial.",
    "MySQL":           "Install MySQL Workbench; replicate small schemas and run queries locally.",
    "Git":             "Complete the interactive Git tutorial at learngitbranching.js.org.",
    "Bootstrap":       "Read Bootstrap 5 docs and rebuild your project's UI using its grid system.",
    "React":           "Start with the official React tutorial at react.dev; build a Todo app.",
    "Node.js":         "Build a simple REST API with Express.js following the official Node.js docs.",
    "PHP":             "Revisit PHP basics on W3Schools, then try building a simple CRUD app.",
    "Laravel":         "Follow the official Laravel 'Getting Started' guide at laravel.com/docs.",
    "Data Structures": "Study Arrays, Stacks, Queues, Trees and Graphs on GeeksforGeeks DSA course.",
    "OOP":             "Understand Encapsulation, Inheritance, Polymorphism and Abstraction with examples.",
    "Machine Learning":"Start with Andrew Ng's ML Specialization on Coursera (audit for free).",
    "Flask":           "Build a simple Flask CRUD app using the official Flask Quickstart guide.",
    "Django":          "Complete the official Django tutorial (Polls app) at djangoproject.com.",
    "Excel":           "Learn VLOOKUP, Pivot Tables and basic formulas via Excel Easy (excel-easy.com).",
    "Statistics":      "Revise mean, median, standard deviation; Khan Academy Statistics is excellent.",
    "MongoDB":         "Try MongoDB University's free M001 course: Introduction to MongoDB.",
    "Linux":           "Practice basic shell commands; OverTheWire Bandit is a fun Linux wargame.",
    "Docker":          "Follow the official Docker 'Get Started' guide at docs.docker.com.",
    "TypeScript":      "Complete the TypeScript Handbook at typescriptlang.org/docs.",
    "Spring":          "Build a REST API using Spring Boot; start with spring.io/quickstart.",
    "AWS":             "Enrol in AWS Cloud Practitioner Essentials (free on AWS Skill Builder).",
    "REST API":        "Learn REST principles and test APIs using Postman; build a simple CRUD API.",
}

# Fallback suggestion for any skill not in the dict
_DEFAULT_SUGGESTION = "Search for free tutorials on YouTube or GeeksforGeeks to get started."


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def compute_recommendations(detected_skills):
    """
    Compare detected_skills against each job role's required skills.

    Args:
        detected_skills: list of canonical skill names (from extract_skills_from_resume)

    Returns:
        list of dicts, sorted by match_percentage descending:
        [
            {
                "role_id"               : int,
                "role_name"             : str,
                "description"           : str,
                "required_skills"       : list[str],
                "matched_skills"        : list[str],
                "missing_skills"        : list[str],
                "required_skills_count" : int,
                "matched_count"         : int,
                "match_percentage"      : float,   # 0.0 – 100.0
            },
            ...
        ]
    """
    detected_set = set(s.lower() for s in detected_skills)

    roles = get_all_roles()
    results = []

    for role in roles:
        role_id   = role["role_id"]
        required  = get_role_skills(role_id)   # list of canonical skill name strings

        if not required:
            continue

        required_lower = [s.lower() for s in required]
        matched  = [s for s in required if s.lower() in detected_set]
        missing  = [s for s in required if s.lower() not in detected_set]

        match_pct = round(len(matched) / len(required) * 100, 1)

        results.append({
            "role_id"               : role_id,
            "role_name"             : role["role_name"],
            "description"           : role.get("description") or "",
            "required_skills"       : required,
            "matched_skills"        : matched,
            "missing_skills"        : missing,
            "required_skills_count" : len(required),
            "matched_count"         : len(matched),
            "match_percentage"      : match_pct,
        })

    # Sort highest match first
    results.sort(key=lambda r: r["match_percentage"], reverse=True)
    return results


def get_skill_gap_for_role(detected_skills, role_id):
    """
    Return skill gap data for a single role.

    Args:
        detected_skills : list of canonical skill names
        role_id         : int

    Returns:
        dict with keys: role_id, role_name, description, matched_skills,
                        missing_skills, learning_suggestions, match_percentage
        or None if role_id is invalid / has no required skills.
    """
    from models.job_model import get_role_by_id

    role = get_role_by_id(role_id)
    if not role:
        return None

    required = get_role_skills(role_id)
    if not required:
        return None

    detected_set = set(s.lower() for s in detected_skills)
    matched = [s for s in required if s.lower() in detected_set]
    missing = [s for s in required if s.lower() not in detected_set]

    match_pct = round(len(matched) / len(required) * 100, 1)

    # Build suggestion list for each missing skill
    suggestions = []
    for skill in missing:
        tip = LEARNING_SUGGESTIONS.get(skill, _DEFAULT_SUGGESTION)
        suggestions.append({"skill": skill, "suggestion": tip})

    return {
        "role_id"           : role_id,
        "role_name"         : role["role_name"],
        "description"       : role.get("description") or "",
        "matched_skills"    : matched,
        "missing_skills"    : missing,
        "learning_suggestions": suggestions,
        "match_percentage"  : match_pct,
    }
