"""
models/resume_model.py
----------------------
Database operations for the `resumes` table.
One resume record per user (enforced by UNIQUE KEY on user_id).
All queries use parameterised statements to prevent SQL injection.
"""

from utils.db import get_db


# ---------------------------------------------------------------------------
# Read
# ---------------------------------------------------------------------------

def get_resume_by_user_id(user_id):
    """
    Fetch the resume belonging to a specific user.

    Returns:
        dict row or None if the user has not created a resume yet.
    """
    try:
        db = get_db()
        with db.cursor() as cur:
            cur.execute(
                "SELECT * FROM resumes WHERE user_id = %s",
                (user_id,)
            )
            return cur.fetchone()
    except Exception:
        return None


def resume_exists(user_id):
    """Return True if the user already has a saved resume."""
    return get_resume_by_user_id(user_id) is not None


# ---------------------------------------------------------------------------
# Write
# ---------------------------------------------------------------------------

def create_resume(user_id, data):
    """
    Insert a new resume record for the given user.

    Args:
        user_id : ID of the logged-in user (FK → users.id).
        data    : dict with resume field values.

    Returns:
        dict: {'success': True, 'resume_id': <int>}  on success.
              {'success': False, 'error': <str>}      on failure.
    """
    try:
        db = get_db()
        with db.cursor() as cur:
            cur.execute(
                """
                INSERT INTO resumes
                    (user_id, resume_title, full_name, email, phone, linkedin,
                     career_objective, education, technical_skills,
                     projects, certifications, achievements, interests,
                     created_at, updated_at)
                VALUES
                    (%s, %s, %s, %s, %s, %s,
                     %s, %s, %s,
                     %s, %s, %s, %s,
                     NOW(), NOW())
                """,
                (
                    user_id,
                    data.get("resume_title", "My Resume"),
                    data.get("full_name", ""),
                    data.get("email", ""),
                    data.get("phone", ""),
                    data.get("linkedin", ""),
                    data.get("career_objective", ""),
                    data.get("education", ""),
                    data.get("technical_skills", ""),
                    data.get("projects", ""),
                    data.get("certifications", ""),
                    data.get("achievements", ""),
                    data.get("interests", ""),
                ),
            )
        db.commit()
        with db.cursor() as cur:
            cur.execute("SELECT LAST_INSERT_ID() AS id")
            row = cur.fetchone()
        return {"success": True, "resume_id": row["id"]}
    except Exception as e:
        return {"success": False, "error": str(e)}


def update_resume(user_id, data):
    """
    Update the existing resume for the given user.

    Returns:
        dict: {'success': True}  or  {'success': False, 'error': <str>}
    """
    try:
        db = get_db()
        with db.cursor() as cur:
            cur.execute(
                """
                UPDATE resumes
                SET resume_title     = %s,
                    full_name        = %s,
                    email            = %s,
                    phone            = %s,
                    linkedin         = %s,
                    career_objective = %s,
                    education        = %s,
                    technical_skills = %s,
                    projects         = %s,
                    certifications   = %s,
                    achievements     = %s,
                    interests        = %s,
                    updated_at       = NOW()
                WHERE user_id = %s
                """,
                (
                    data.get("resume_title", "My Resume"),
                    data.get("full_name", ""),
                    data.get("email", ""),
                    data.get("phone", ""),
                    data.get("linkedin", ""),
                    data.get("career_objective", ""),
                    data.get("education", ""),
                    data.get("technical_skills", ""),
                    data.get("projects", ""),
                    data.get("certifications", ""),
                    data.get("achievements", ""),
                    data.get("interests", ""),
                    user_id,
                ),
            )
        db.commit()
        return {"success": True}
    except Exception as e:
        return {"success": False, "error": str(e)}
