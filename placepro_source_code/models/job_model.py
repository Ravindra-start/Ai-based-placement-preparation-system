"""
models/job_model.py
--------------------
Phase 3 — Job Role data-access layer.

Provides read-only helpers for the job_roles and role_skills tables.
All DB calls use the existing get_db() helper from utils/db.py.

Note: The job_roles table uses 'id' as the primary key column name.
      The role_skills table uses 'id' as PK and 'role_id' as FK.
      Returned dicts alias 'id' as 'role_id' for clarity in callers.
"""

from utils.db import get_db


def get_all_roles():
    """
    Return all rows from job_roles as a list of dicts.

    Returns:
        list of dicts: [{"role_id": int, "role_name": str, "description": str}, ...]
    """
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "SELECT id AS role_id, role_name, description FROM job_roles ORDER BY id ASC"
    )
    rows = cursor.fetchall()
    cursor.close()
    return rows


def get_role_by_id(role_id):
    """
    Return a single job_roles row for the given role_id, or None.

    Args:
        role_id: int

    Returns:
        dict (with key 'role_id') or None
    """
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "SELECT id AS role_id, role_name, description FROM job_roles WHERE id = %s",
        (role_id,)
    )
    row = cursor.fetchone()
    cursor.close()
    return row


def get_role_skills(role_id):
    """
    Return a list of skill_name strings for the given role_id.

    Args:
        role_id: int

    Returns:
        list of str  (may be empty if role has no skills defined)
    """
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "SELECT skill_name FROM role_skills WHERE role_id = %s ORDER BY id ASC",
        (role_id,)
    )
    rows = cursor.fetchall()
    cursor.close()
    return [row["skill_name"] for row in rows]
