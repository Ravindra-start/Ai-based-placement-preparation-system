"""
routes/profile_routes.py
------------------------
Handles student profile view and edit.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models.user_model import get_user_by_id
from models.profile_model import (
    get_profile_by_user_id,
    create_profile,
    update_profile,
    calculate_completion,
)
from utils.auth import login_required, get_current_user_id
from utils.validators import sanitise_string

profile_bp = Blueprint("profile", __name__)

# Default values for department/university (can be changed by other users)
DEFAULT_DEPT = "Computer Science and Design"
DEFAULT_UNI  = "Vel Tech Rangarajan Dr. Sagunthala R&D Institute of Science and Technology"


@profile_bp.route("/profile")
@login_required
def view_profile():
    """Display the student's current profile."""
    user_id = get_current_user_id()
    user    = get_user_by_id(user_id)
    profile = get_profile_by_user_id(user_id)
    completion = calculate_completion(user, profile)

    return render_template(
        "profile.html",
        user=user,
        profile=profile,
        completion=completion,
    )


@profile_bp.route("/profile/edit", methods=["GET", "POST"])
@login_required
def edit_profile():
    """Show and handle the profile edit form."""
    user_id = get_current_user_id()
    user    = get_user_by_id(user_id)
    profile = get_profile_by_user_id(user_id)

    if request.method == "POST":
        data = {
            "student_id":         sanitise_string(request.form.get("student_id", "")),
            "department":         sanitise_string(request.form.get("department", "")),
            "university":         sanitise_string(request.form.get("university", "")),
            "education":          sanitise_string(request.form.get("education", "")),
            "skills":             sanitise_string(request.form.get("skills", ""), max_length=1000),
            "interests":          sanitise_string(request.form.get("interests", ""), max_length=1000),
            "career_preference":  sanitise_string(request.form.get("career_preference", "")),
        }

        if profile:
            result = update_profile(user_id, data)
        else:
            result = create_profile(user_id, data)

        if result["success"]:
            flash("Profile updated successfully.", "success")
            return redirect(url_for("profile.view_profile"))
        else:
            flash("An error occurred while saving your profile. Please try again.", "danger")

    # Pre-fill defaults for new profiles
    if not profile:
        profile = {
            "student_id":        user.get("student_id", ""),
            "department":        DEFAULT_DEPT,
            "university":        DEFAULT_UNI,
            "education":         "",
            "skills":            "",
            "interests":         "",
            "career_preference": "",
        }

    return render_template(
        "profile_edit.html",
        user=user,
        profile=profile,
        default_dept=DEFAULT_DEPT,
        default_uni=DEFAULT_UNI,
    )
