"""
models/user_model.py
--------------------
Database operations for the `users` table.
All queries use parameterised statements to prevent SQL injection.
"""

from utils.db import get_db
from werkzeug.security import generate_password_hash, check_password_hash


def create_user(name, email, password, student_id):
    """
    Insert a new user into the database.

    Returns:
        dict: {'success': True, 'user_id': <int>}  on success.
              {'success': False, 'error': <str>}    on failure.
    """
    # Use pbkdf2:sha256 explicitly — scrypt is not available on all Python 3.9 builds
    password_hash = generate_password_hash(password, method="pbkdf2:sha256")
    try:
        db = get_db()
        with db.cursor() as cur:
            cur.execute(
                """
                INSERT INTO users (name, email, password_hash, student_id, created_at, updated_at)
                VALUES (%s, %s, %s, %s, NOW(), NOW())
                """,
                (name, email, password_hash, student_id),
            )
        db.commit()
        # Fetch the newly created user ID
        with db.cursor() as cur:
            cur.execute("SELECT LAST_INSERT_ID() AS id")
            row = cur.fetchone()
        return {"success": True, "user_id": row["id"]}
    except Exception as e:
        error_str = str(e)
        if "Duplicate entry" in error_str and "email" in error_str:
            return {"success": False, "error": "email_duplicate"}
        if "Duplicate entry" in error_str and "student_id" in error_str:
            return {"success": False, "error": "student_id_duplicate"}
        return {"success": False, "error": "db_error"}


def get_user_by_email(email):
    """Fetch a user record by email. Returns dict row or None."""
    try:
        db = get_db()
        with db.cursor() as cur:
            cur.execute("SELECT * FROM users WHERE email = %s", (email,))
            return cur.fetchone()
    except Exception:
        return None


def get_user_by_id(user_id):
    """Fetch a user record by primary key. Returns dict row or None."""
    try:
        db = get_db()
        with db.cursor() as cur:
            cur.execute("SELECT * FROM users WHERE id = %s", (user_id,))
            return cur.fetchone()
    except Exception:
        return None


def verify_password(user, plain_password):
    """Check a plain-text password against the stored hash."""
    if not user:
        return False
    return check_password_hash(user["password_hash"], plain_password)


def email_exists(email):
    """Return True if the email is already registered."""
    return get_user_by_email(email) is not None


def student_id_exists(student_id):
    """Return True if the student ID is already registered."""
    try:
        db = get_db()
        with db.cursor() as cur:
            cur.execute("SELECT id FROM users WHERE student_id = %s", (student_id,))
            return cur.fetchone() is not None
    except Exception:
        return False
