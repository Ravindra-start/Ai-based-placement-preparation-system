"""
utils/auth.py
-------------
Authentication helpers — login guard decorator and session utilities.
"""

from functools import wraps
from flask import session, redirect, url_for, flash


def login_required(f):
    """
    Decorator: redirect unauthenticated users to the login page.
    Usage:
        @login_required
        def my_view():
            ...
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)
    return decorated_function


def get_current_user_id():
    """Return the logged-in user's ID from the session, or None."""
    return session.get("user_id")


def login_user(user):
    """Store the user's ID and name in the session."""
    session.clear()
    session["user_id"] = user["id"]
    session["user_name"] = user["name"]


def logout_user():
    """Clear the session."""
    session.clear()
