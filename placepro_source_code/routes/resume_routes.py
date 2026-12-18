"""
routes/resume_routes.py
-----------------------
Phase 2 — Resume Builder

Protected routes:
  GET  /resume-builder          → show builder form (pre-filled from profile)
  POST /resume-builder          → save (create or update) resume
  GET  /resume-preview          → show saved resume in a print-friendly layout

A user can only access their own resume.
Unauthenticated users are redirected to login via @login_required.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash
from models.user_model import get_user_by_id
from models.profile_model import get_profile_by_user_id
from models.resume_model import (
    get_resume_by_user_id,
    resume_exists,
    create_resume,
    update_resume,
)
from utils.auth import login_required, get_current_user_id
from utils.validators import sanitise_string

resume_bp = Blueprint("resume", __name__)


# ---------------------------------------------------------------------------
# Helper: collect and sanitise form data
# ---------------------------------------------------------------------------

def _collect_form_data(form):
    """Extract and sanitise all resume fields from a submitted form."""
    return {
        "resume_title":     sanitise_string(form.get("resume_title", "My Resume")),
        "full_name":        sanitise_string(form.get("full_name", "")),
        "email":            sanitise_string(form.get("email", "")),
        "phone":            sanitise_string(form.get("phone", "")),
        "linkedin":         sanitise_string(form.get("linkedin", "")),
        "career_objective": sanitise_string(form.get("career_objective", ""), max_length=2000),
        "education":        sanitise_string(form.get("education", ""), max_length=2000),
        "technical_skills": sanitise_string(form.get("technical_skills", ""), max_length=2000),
        "projects":         sanitise_string(form.get("projects", ""), max_length=5000),
        "certifications":   sanitise_string(form.get("certifications", ""), max_length=2000),
        "achievements":     sanitise_string(form.get("achievements", ""), max_length=2000),
        "interests":        sanitise_string(form.get("interests", ""), max_length=1000),
    }


def _validate_form_data(data):
    """
    Basic validation — only the most essential fields are required.
    Returns a list of error strings (empty list = valid).
    """
    errors = []
    if not data["full_name"]:
        errors.append("Full name is required.")
    if not data["email"]:
        errors.append("Email address is required.")
    return errors


def _prefill_from_profile(user, profile):
    """
    Build a dict pre-filled with existing profile data.
    The student can still edit every field before saving.
    """
    return {
        "resume_title":     "My Resume",
        "full_name":        user.get("name", "") if user else "",
        "email":            user.get("email", "") if user else "",
        "phone":            "",
        "linkedin":         "",
        "career_objective": "",
        "education":        profile.get("education", "") if profile else "",
        "technical_skills": profile.get("skills", "") if profile else "",
        "projects":         "",
        "certifications":   "",
        "achievements":     "",
        "interests":        profile.get("interests", "") if profile else "",
    }


# ---------------------------------------------------------------------------
# Resume Builder — GET shows the form, POST saves it
# ---------------------------------------------------------------------------

@resume_bp.route("/resume-builder", methods=["GET", "POST"])
@login_required
def resume_builder():
    """Show the resume builder form and handle save."""
    user_id = get_current_user_id()
    user    = get_user_by_id(user_id)
    profile = get_profile_by_user_id(user_id)
    resume  = get_resume_by_user_id(user_id)

    if request.method == "POST":
        data   = _collect_form_data(request.form)
        errors = _validate_form_data(data)

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template(
                "resume_builder.html",
                user=user,
                form_data=data,
                has_resume=resume is not None,
            )

        if resume_exists(user_id):
            result = update_resume(user_id, data)
            action = "updated"
        else:
            result = create_resume(user_id, data)
            action = "created"

        if result["success"]:
            flash(f"Resume {action} successfully.", "success")
            return redirect(url_for("resume.resume_preview"))
        else:
            flash("An error occurred while saving your resume. Please try again.", "danger")
            return render_template(
                "resume_builder.html",
                user=user,
                form_data=data,
                has_resume=resume is not None,
            )

    # GET — pre-fill from existing resume; if none, pre-fill from profile
    if resume:
        form_data = dict(resume)          # already a dict (DictCursor)
    else:
        form_data = _prefill_from_profile(user, profile)

    return render_template(
        "resume_builder.html",
        user=user,
        form_data=form_data,
        has_resume=resume is not None,
    )


# ---------------------------------------------------------------------------
# Resume Preview
# ---------------------------------------------------------------------------

@resume_bp.route("/resume-preview")
@login_required
def resume_preview():
    """Display the saved resume in a clean, print-friendly layout."""
    user_id = get_current_user_id()
    resume  = get_resume_by_user_id(user_id)

    if not resume:
        flash("You have not created a resume yet. Please fill in the form below.", "warning")
        return redirect(url_for("resume.resume_builder"))

    return render_template("resume_preview.html", resume=resume)
