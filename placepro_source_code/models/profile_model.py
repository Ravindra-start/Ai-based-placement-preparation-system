"""
models/profile_model.py
-----------------------
Database operations for the `student_profiles` table.
All queries use parameterised statements to prevent SQL injection.
"""

from utils.db import get_db


def get_profile_by_user_id(user_id):
    """Fetch the student profile linked to a user ID. Returns dict or None."""
    try:
        db = get_db()
        with db.cursor() as cur:
            cur.execute(
                "SELECT * FROM student_profiles WHERE user_id = %s", (user_id,)
            )
            return cur.fetchone()
    except Exception:
        return None


def create_profile(user_id, data):
    """
    Insert a new student profile record.

    Returns:
        dict: {'success': True}  or  {'success': False, 'error': <str>}
    """
    try:
        db = get_db()
        with db.cursor() as cur:
            cur.execute(
                """
                INSERT INTO student_profiles
                    (user_id, student_id, department, university, education,
                     skills, interests, career_preference, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
                """,
                (
                    user_id,
                    data.get("student_id", ""),
                    data.get("department", ""),
                    data.get("university", ""),
                    data.get("education", ""),
                    data.get("skills", ""),
                    data.get("interests", ""),
                    data.get("career_preference", ""),
                ),
            )
        db.commit()
        return {"success": True}
    except Exception as e:
        return {"success": False, "error": str(e)}


def update_profile(user_id, data):
    """
    Update an existing student profile.

    Returns:
        dict: {'success': True}  or  {'success': False, 'error': <str>}
    """
    try:
        db = get_db()
        with db.cursor() as cur:
            cur.execute(
                """
                UPDATE student_profiles
                SET department        = %s,
                    university        = %s,
                    education         = %s,
                    skills            = %s,
                    interests         = %s,
                    career_preference = %s,
                    updated_at        = NOW()
                WHERE user_id = %s
                """,
                (
                    data.get("department", ""),
                    data.get("university", ""),
                    data.get("education", ""),
                    data.get("skills", ""),
                    data.get("interests", ""),
                    data.get("career_preference", ""),
                    user_id,
                ),
            )
        db.commit()
        return {"success": True}
    except Exception as e:
        return {"success": False, "error": str(e)}


def calculate_completion(user, profile):
    """
    Calculate what percentage of the profile has been filled in.
    Returns an integer 0–100.
    """
    if not profile:
        return 0

    fields = [
        user.get("name"),
        user.get("email"),
        profile.get("student_id"),
        profile.get("department"),
        profile.get("university"),
        profile.get("education"),
        profile.get("skills"),
        profile.get("interests"),
        profile.get("career_preference"),
    ]

    filled = sum(1 for f in fields if f and str(f).strip())
    return int((filled / len(fields)) * 100)
