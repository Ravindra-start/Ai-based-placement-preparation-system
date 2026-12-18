"""
routes/auth_routes.py
---------------------
Handles user registration, login, and logout.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models.user_model import create_user, get_user_by_email, verify_password
from utils.validators import is_valid_email, is_strong_password, sanitise_string
from utils.auth import login_user, logout_user

auth_bp = Blueprint("auth", __name__)


# ---------------------------------------------------------------------------
# Registration
# ---------------------------------------------------------------------------

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    """Show registration form and handle submission."""

    # If already logged in, redirect to dashboard
    if "user_id" in session:
        return redirect(url_for("dashboard.dashboard"))

    if request.method == "POST":
        name       = sanitise_string(request.form.get("name", ""))
        email      = sanitise_string(request.form.get("email", "")).lower()
        student_id = sanitise_string(request.form.get("student_id", ""))
        password   = request.form.get("password", "")
        confirm    = request.form.get("confirm_password", "")

        errors = []

        # --- Field validation ---
        if not name:
            errors.append("Full name is required.")
        if not email:
            errors.append("Email address is required.")
        elif not is_valid_email(email):
            errors.append("Please enter a valid email address.")
        if not student_id:
            errors.append("Student ID is required.")
        if not password:
            errors.append("Password is required.")
        elif not is_strong_password(password):
            errors.append("Password must be at least 6 characters long.")
        if password != confirm:
            errors.append("Passwords do not match.")

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template(
                "register.html",
                form_data={"name": name, "email": email, "student_id": student_id},
            )

        # --- Database operation ---
        result = create_user(name, email, password, student_id)

        if result["success"]:
            flash("Registration successful! Please log in.", "success")
            return redirect(url_for("auth.login"))
        elif result["error"] == "email_duplicate":
            flash("That email address is already registered.", "danger")
        elif result["error"] == "student_id_duplicate":
            flash("That Student ID is already registered.", "danger")
        else:
            flash("A database error occurred. Please try again later.", "danger")

        return render_template(
            "register.html",
            form_data={"name": name, "email": email, "student_id": student_id},
        )

    return render_template("register.html", form_data={})


# ---------------------------------------------------------------------------
# Login
# ---------------------------------------------------------------------------

@auth_bp.route("/login", methods=["GET", "POST"])
@auth_bp.route("/", methods=["GET", "POST"])
def login():
    """Show login form and handle submission."""

    if "user_id" in session:
        return redirect(url_for("dashboard.dashboard"))

    if request.method == "POST":
        email    = sanitise_string(request.form.get("email", "")).lower()
        password = request.form.get("password", "")

        if not email or not password:
            flash("Email and password are required.", "danger")
            return render_template("login.html")

        user = get_user_by_email(email)

        if user and verify_password(user, password):
            login_user(user)
            flash(f"Welcome back, {user['name']}!", "success")
            return redirect(url_for("dashboard.dashboard"))
        else:
            flash("Invalid email or password.", "danger")
            return render_template("login.html")

    return render_template("login.html")


# ---------------------------------------------------------------------------
# Logout
# ---------------------------------------------------------------------------

@auth_bp.route("/logout")
def logout():
    """Clear the session and redirect to login."""
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))
