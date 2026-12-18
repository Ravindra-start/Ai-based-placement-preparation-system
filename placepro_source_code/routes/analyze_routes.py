"""
routes/analyze_routes.py
-------------------------
Phase 3 — Resume Analyzer, Job Recommendations, Skill Gap routes.

Blueprint name : analyze_bp
URL prefix     : (none)

Routes:
    GET /resume-analyze         -> analyze.resume_analyze
    GET /recommendations        -> analyze.recommendations
    GET /skill-gap/<int:role_id>-> analyze.skill_gap
"""

from flask import Blueprint, render_template, redirect, url_for, flash, abort

from utils.auth import login_required, get_current_user_id
from models.resume_model import get_resume_by_user_id
from services.resume_analyzer_service import extract_skills_from_resume
from services.recommendation_service import compute_recommendations, get_skill_gap_for_role

analyze_bp = Blueprint("analyze", __name__)


# ---------------------------------------------------------------------------
# Resume Analyzer
# ---------------------------------------------------------------------------

@analyze_bp.route("/resume-analyze")
@login_required
def resume_analyze():
    """
    Display the student's extracted skills from their stored resume.
    Redirects to the resume builder if no resume exists yet.
    """
    user_id = get_current_user_id()
    resume = get_resume_by_user_id(user_id)
    if not resume:
        flash("Please create your resume first before analysing it.", "warning")
        return redirect(url_for("resume.resume_builder"))

    analysis = extract_skills_from_resume(resume)
    return render_template(
        "resume_analyze.html",
        resume=resume,
        detected_skills=analysis["detected_skills"],
        skill_count=analysis["skill_count"],
        source_text_len=analysis["source_text_len"],
    )


# ---------------------------------------------------------------------------
# Job Recommendations
# ---------------------------------------------------------------------------

@analyze_bp.route("/recommendations")
@login_required
def recommendations():
    """
    Show all job roles with skill match percentages based on the student's resume.
    Redirects to resume builder if no resume exists.
    Shows an empty-state message if no skills are detected.
    """
    user_id = get_current_user_id()
    resume = get_resume_by_user_id(user_id)
    if not resume:
        flash("Please create your resume first to view recommendations.", "warning")
        return redirect(url_for("resume.resume_builder"))

    analysis  = extract_skills_from_resume(resume)
    detected  = analysis["detected_skills"]
    rec_list  = compute_recommendations(detected) if detected else []

    return render_template(
        "recommendations.html",
        resume=resume,
        detected_skills=detected,
        recommendations=rec_list,
        no_skills=(len(detected) == 0),
    )


# ---------------------------------------------------------------------------
# Skill Gap
# ---------------------------------------------------------------------------

@analyze_bp.route("/skill-gap/<int:role_id>")
@login_required
def skill_gap(role_id):
    """
    Show the skill gap for a specific job role based on the student's resume.
    Returns 404 if the role does not exist.
    Redirects to resume builder if no resume exists.
    """
    user_id = get_current_user_id()
    resume = get_resume_by_user_id(user_id)
    if not resume:
        flash("Please create your resume first to view skill gap analysis.", "warning")
        return redirect(url_for("resume.resume_builder"))

    analysis  = extract_skills_from_resume(resume)
    detected  = analysis["detected_skills"]

    gap_data = get_skill_gap_for_role(detected, role_id)
    if gap_data is None:
        abort(404)

    return render_template(
        "skill_gap.html",
        resume=resume,
        detected_skills=detected,
        gap=gap_data,
    )
