"""
models/preparation_model.py
----------------------------
Phase 5 — Database access layer for student_target_roles.

Responsibilities:
  - Store / update a student's selected target job role (one per user).
  - Retrieve the stored target role for a user.
  - Retrieve the latest assessment attempt per category for a user
    (used by the personalisation service to find weak topics).

All queries use parameterised statements.
Students can only read/write their own target-role record.
"""

from utils.db import get_db


# ---------------------------------------------------------------------------
# Target role CRUD
# ---------------------------------------------------------------------------

def get_target_role(user_id):
    """
    Return the student's stored target role, or None.

    Returns:
        dict with keys: id, user_id, role_id, role_name, description
        or None if the student has not selected a target role.
    """
    db = get_db()
    with db.cursor() as cur:
        cur.execute(
            """
            SELECT str.id, str.user_id, str.role_id,
                   jr.role_name, jr.description
            FROM student_target_roles str
            JOIN job_roles jr ON str.role_id = jr.id
            WHERE str.user_id = %s
            """,
            (user_id,)
        )
        return cur.fetchone()


def set_target_role(user_id, role_id):
    """
    Insert or update the student's target role (one per student).

    Args:
        user_id : int
        role_id : int — must be a valid job_roles.id

    Returns:
        dict: {'success': True} or {'success': False, 'error': <str>}
    """
    try:
        db = get_db()
        with db.cursor() as cur:
            cur.execute(
                """
                INSERT INTO student_target_roles (user_id, role_id, selected_at, updated_at)
                VALUES (%s, %s, NOW(), NOW())
                ON DUPLICATE KEY UPDATE role_id = VALUES(role_id), updated_at = NOW()
                """,
                (user_id, role_id)
            )
        db.commit()
        return {"success": True}
    except Exception as e:
        return {"success": False, "error": str(e)}


# ---------------------------------------------------------------------------
# Assessment history helpers used by personalisation
# ---------------------------------------------------------------------------

def get_latest_attempt_per_category(user_id):
    """
    Return the most recent assessment attempt for each category for a user.

    Returns:
        list of dicts: [{id, category, score_percentage, completed_at}, ...]
        Empty list if the user has no attempts.
    """
    db = get_db()
    with db.cursor() as cur:
        cur.execute(
            """
            SELECT a.id, a.category, a.score_percentage, a.completed_at
            FROM assessment_attempts a
            INNER JOIN (
                SELECT category, MAX(completed_at) AS latest
                FROM assessment_attempts
                WHERE user_id = %s
                GROUP BY category
            ) latest_per_cat
            ON a.category = latest_per_cat.category
            AND a.completed_at = latest_per_cat.latest
            WHERE a.user_id = %s
            ORDER BY a.category ASC
            """,
            (user_id, user_id)
        )
        return cur.fetchall()


def get_weak_topics_for_user(user_id, threshold=60):
    """
    Identify weak topics across all of a student's latest assessment attempts.

    A topic is weak when the student's per-topic score in the most recent
    attempt for that category is below `threshold` percent.

    Args:
        user_id   : int
        threshold : int — scores below this are considered weak (default 60)

    Returns:
        list of dicts:
            [{category, topic, correct, total, percentage}, ...]
        Empty list if the user has no assessment history.
    """
    latest_attempts = get_latest_attempt_per_category(user_id)
    if not latest_attempts:
        return []

    attempt_ids = [a["id"] for a in latest_attempts]

    # Build per-topic performance from stored student_responses joined
    # with questions, restricted to the latest attempt ids.
    if not attempt_ids:
        return []

    placeholders = ", ".join(["%s"] * len(attempt_ids))
    db = get_db()
    with db.cursor() as cur:
        cur.execute(
            f"""
            SELECT aa.category,
                   q.topic,
                   SUM(sr.is_correct)                        AS correct,
                   COUNT(sr.id)                              AS total,
                   ROUND(SUM(sr.is_correct)/COUNT(sr.id)*100, 1) AS percentage
            FROM student_responses sr
            JOIN questions          q  ON sr.question_id = q.id
            JOIN assessment_attempts aa ON sr.attempt_id  = aa.id
            WHERE sr.attempt_id IN ({placeholders})
              AND aa.user_id = %s
            GROUP BY aa.category, q.topic
            HAVING percentage < %s
            ORDER BY percentage ASC
            """,
            (*attempt_ids, user_id, threshold)
        )
        return cur.fetchall()
