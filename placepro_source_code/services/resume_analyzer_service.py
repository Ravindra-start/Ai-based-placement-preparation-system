"""
services/resume_analyzer_service.py
------------------------------------
Phase 3 — Resume Skill Extractor

Identifies technical skills from a student's stored resume text using
a controlled skill vocabulary and regular-expression matching.

This is a rule-based extractor — it is NOT described as AI or NLP.
Accuracy depends on the student entering recognisable skill names.

Canonical skill names (values in SKILL_PATTERNS) MUST match the
skill_name values stored in the role_skills table.
"""

import re


# ---------------------------------------------------------------------------
# Skill vocabulary
# ---------------------------------------------------------------------------
# Key   = canonical display name  (must match role_skills.skill_name)
# Value = list of regex patterns to search for in resume text (case-insensitive)
#
# Word-boundary (\b) prevents false matches inside other words.
# Longer / more specific patterns must be listed BEFORE shorter ones
# where there is overlap (e.g. "Data Structures" before a hypothetical "Data").
# ---------------------------------------------------------------------------

SKILL_PATTERNS = {
    "Data Structures": [r"\bdata\s+structures?\b", r"\bdsa\b"],
    "Machine Learning":[r"\bmachine\s+learning\b"],
    "Node.js":         [r"\bnode\.js\b", r"\bnodejs\b", r"\bnode\s+js\b"],
    "REST API":        [r"\brest\s*api\b", r"\brestful\s*api\b"],
    "Spring":          [r"\bspring(?:\s+boot)?\b"],
    "React":           [r"\breact(?:\.?js)?\b"],
    "Bootstrap":       [r"\bbootstrap\b"],
    "JavaScript":      [r"\bjavascript\b", r"\bjava\s*script\b", r"\bjs\b"],
    "TypeScript":      [r"\btypescript\b"],
    "Laravel":         [r"\blaravel\b"],
    "MongoDB":         [r"\bmongodb?\b", r"\bmongo\b"],
    "Django":          [r"\bdjango\b"],
    "Flask":           [r"\bflask\b"],
    "MySQL":           [r"\bmysql\b", r"\bmy\s*sql\b"],
    "Statistics":      [r"\bstatistics?\b", r"\bstats\b"],
    "Docker":          [r"\bdocker\b"],
    "Linux":           [r"\blinux\b"],
    "AWS":             [r"\baws\b", r"\bamazon\s+web\s+services\b"],
    "PHP":             [r"\bphp\b"],
    "Excel":           [r"\bexcel\b", r"\bms\s+excel\b", r"\bmicrosoft\s+excel\b"],
    "HTML":            [r"\bhtml5?\b"],
    "CSS":             [r"\bcss3?\b"],
    "SQL":             [r"\bsql\b"],
    "OOP":             [r"\boops?\b", r"\bobject[- ]oriented\b"],
    "Git":             [r"\bgit\b"],
    "Java":            [r"\bjava\b"],
    "Python":          [r"\bpython\b"],
    "C++":             [r"\bc\+\+\b", r"\bcpp\b"],
    "C":               [r"\bc\b"],
}

# Skills sorted so longer/more-specific patterns come first (already ordered above).
# The list is used in order during extraction to prevent double-counting.
_SKILL_ORDER = list(SKILL_PATTERNS.keys())


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def extract_skills_from_resume(resume):
    """
    Extract canonical skill names from a resume dict (as stored in DB).

    Text is gathered from these resume fields (in priority order):
      technical_skills, projects, career_objective, certifications,
      achievements, interests

    Args:
        resume: dict returned by models/resume_model.get_resume_by_user_id()

    Returns:
        dict:
            detected_skills  : list of canonical skill names (sorted)
            skill_count      : int
            source_text_len  : int  (characters of combined text searched)
    """
    if not resume:
        return {"detected_skills": [], "skill_count": 0, "source_text_len": 0}

    # Combine all relevant text fields into one searchable string
    fields = [
        resume.get("technical_skills") or "",
        resume.get("projects")         or "",
        resume.get("career_objective") or "",
        resume.get("certifications")   or "",
        resume.get("achievements")     or "",
        resume.get("interests")        or "",
    ]
    combined = " ".join(fields).lower()

    detected = []
    for skill_name in _SKILL_ORDER:
        patterns = SKILL_PATTERNS[skill_name]
        for pattern in patterns:
            if re.search(pattern, combined, re.IGNORECASE):
                detected.append(skill_name)
                break  # found this skill; move to next skill

    return {
        "detected_skills": sorted(detected),
        "skill_count":     len(detected),
        "source_text_len": len(combined),
    }


def normalise_skill_list(raw_skills_text):
    """
    Given a comma- or newline-separated string of skills (e.g. from the
    student profile's skills field), return a list of canonical skill names
    that match our vocabulary.

    Useful for quick profile-based matching without a full resume.

    Args:
        raw_skills_text: str  (e.g. "Python, Flask, HTML5, My SQL")

    Returns:
        list of canonical skill names
    """
    if not raw_skills_text:
        return []

    combined = raw_skills_text.lower()
    detected = []
    for skill_name in _SKILL_ORDER:
        patterns = SKILL_PATTERNS[skill_name]
        for pattern in patterns:
            if re.search(pattern, combined, re.IGNORECASE):
                detected.append(skill_name)
                break
    return sorted(detected)
