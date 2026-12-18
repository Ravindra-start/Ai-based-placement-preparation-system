"""
routes/preparation_routes.py
-----------------------------
Phase 5 — Personalised Preparation routes.

Endpoints:
  GET  /preparation            — view personalised preparation plan
  POST /preparation/set-role   — save student's chosen target role

Blueprint name: preparation
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash

from utils.auth import login_required, get_current_user_id
from models.preparation_model import (
    get_target_role,
    set_target_role,
    get_weak_topics_for_user,
)
from models.resume_model import get_resume_by_user_id
from models.job_model import get_all_roles, get_role_by_id
from services.resume_analyzer_service import extract_skills_from_resume
from services.recommendation_service import get_skill_gap_for_role
from services.personalization_service import build_preparation_plan
from services.assessment_service import WEAK_TOPIC_THRESHOLD

preparation_bp = Blueprint("preparation", __name__)


# ---------------------------------------------------------------------------
# GET /preparation — main personalised preparation page
# ---------------------------------------------------------------------------

@preparation_bp.route("/preparation")
@login_required
def preparation():
    """
    Display the personalised placement preparation plan for the logged-in student.

    Data pipeline (all from real stored data — nothing fabricated):
      1. Load resume → extract skills
      2. Load student's target role
      3. Compute skill gap for target role
      4. Load weak assessment topics (from latest attempt per category)
      5. Build preparation plan via personalization_service
    """
    user_id = get_current_user_id()
    all_roles = get_all_roles()

    # ------------------------------------------------------------------
    # Step 1 — Resume + extracted skills
    # ------------------------------------------------------------------
    resume = get_resume_by_user_id(user_id)
    has_resume = resume is not None

    detected_skills = []
    if has_resume:
        analysis = extract_skills_from_resume(resume)
        detected_skills = analysis.get("detected_skills", [])

    # ------------------------------------------------------------------
    # Step 2 — Target role
    # ------------------------------------------------------------------
    target = get_target_role(user_id)         # None if not selected

    # ------------------------------------------------------------------
    # Step 3 — Skill gap for target role
    # ------------------------------------------------------------------
    role_data = None
    if target and detected_skills is not None:
        role_data = get_skill_gap_for_role(detected_skills, target["role_id"])
    elif target and not has_resume:
        # Role is set but no resume — still show role info without gap
        role_obj = get_role_by_id(target["role_id"])
        if role_obj:
            role_data = {
                "role_id":        role_obj["role_id"],
                "role_name":      role_obj["role_name"],
                "description":    role_obj.get("description", ""),
                "matched_skills": [],
                "missing_skills": [],
                "learning_suggestions": [],
                "match_percentage": 0.0,
            }

    # ------------------------------------------------------------------
    # Step 4 — Weak assessment topics
    # ------------------------------------------------------------------
    weak_topics = get_weak_topics_for_user(user_id, threshold=WEAK_TOPIC_THRESHOLD)

    # ------------------------------------------------------------------
    # Step 5 — Build plan
    # ------------------------------------------------------------------
    plan = build_preparation_plan(detected_skills, role_data, weak_topics)

    return render_template(
        "preparation.html",
        plan=plan,
        all_roles=all_roles,
        target=target,
        weak_topics=weak_topics,
        threshold=WEAK_TOPIC_THRESHOLD,
    )


# ---------------------------------------------------------------------------
# POST /preparation/set-role — save target role
# ---------------------------------------------------------------------------

@preparation_bp.route("/preparation/set-role", methods=["POST"])
@login_required
def set_role():
    """
    Save the student's chosen target job role and redirect back to the
    preparation page.
    """
    user_id = get_current_user_id()
    role_id_str = request.form.get("role_id", "").strip()

    if not role_id_str or not role_id_str.isdigit():
        flash("Please select a valid target role.", "warning")
        return redirect(url_for("preparation.preparation"))

    role_id = int(role_id_str)

    # Validate that role_id actually exists
    role = get_role_by_id(role_id)
    if not role:
        flash("Selected role not found. Please choose a valid role.", "danger")
        return redirect(url_for("preparation.preparation"))

    result = set_target_role(user_id, role_id)
    if result["success"]:
        flash(
            f"Target role set to '{role['role_name']}'. "
            "Your preparation plan has been updated.",
            "success"
        )
    else:
        flash("Could not save target role. Please try again.", "danger")

    return redirect(url_for("preparation.preparation"))
