"""
routes/assessment_routes.py
-----------------------------
Phase 4 — Placement Assessment routes.

Blueprint  : assessment_bp
URL prefix : /assessment

Routes:
  GET  /assessments                     → assessment.assessment_list
  GET  /assessment/<category>           → assessment.take_assessment
  POST /assessment/<category>/submit    → assessment.submit_assessment
  GET  /assessment/result/<attempt_id>  → assessment.view_result
  GET  /assessment/review/<attempt_id>  → assessment.review_answers
  GET  /assessment/history              → assessment.history
"""

from flask import (Blueprint, render_template, redirect, url_for,
                   flash, request, abort)

from utils.auth import login_required, get_current_user_id
from models.assessment_model import (
    get_category_stats, get_questions_by_category,
    get_attempt_by_id, get_attempts_by_user,
    get_responses_for_attempt,
)
from services.assessment_service import (
    process_submission, get_result_for_attempt,
    WEAK_TOPIC_THRESHOLD,
)

assessment_bp = Blueprint("assessment", __name__)


# ---------------------------------------------------------------------------
# Assessment list — choose a category
# ---------------------------------------------------------------------------

@assessment_bp.route("/assessments")
@login_required
def assessment_list():
    """Show all available assessment categories with question counts."""
    stats = get_category_stats()
    return render_template("assessments.html", categories=stats)


# ---------------------------------------------------------------------------
# Take assessment
# ---------------------------------------------------------------------------

@assessment_bp.route("/assessment/<category>")
@login_required
def take_assessment(category):
    """
    Display all questions for the selected category.
    Shows the question form — answers submitted via POST to submit_assessment.
    """
    questions = get_questions_by_category(category)
    if not questions:
        flash(f'No questions found for "{category}".', "warning")
        return redirect(url_for("assessment.assessment_list"))

    return render_template(
        "assessment_take.html",
        category=category,
        questions=questions,
        total=len(questions),
    )


# ---------------------------------------------------------------------------
# Submit assessment
# ---------------------------------------------------------------------------

@assessment_bp.route("/assessment/<category>/submit", methods=["POST"])
@login_required
def submit_assessment(category):
    """
    Process submitted answers, calculate score, store attempt + responses,
    then redirect to the result page.
    """
    user_id = get_current_user_id()

    # Collect answers: form field names are "q_<question_id>"
    submitted_answers = {}
    for key, value in request.form.items():
        if key.startswith("q_"):
            q_id = key[2:]          # strip "q_" prefix
            submitted_answers[q_id] = value.strip().upper()

    if not submitted_answers:
        flash("No answers submitted. Please answer at least one question.", "warning")
        return redirect(url_for("assessment.take_assessment", category=category))

    result = process_submission(user_id, category, submitted_answers)
    if result is None:
        flash(f'Could not process assessment for "{category}".', "danger")
        return redirect(url_for("assessment.assessment_list"))

    return redirect(url_for("assessment.view_result",
                            attempt_id=result["attempt_id"]))


# ---------------------------------------------------------------------------
# Result page
# ---------------------------------------------------------------------------

@assessment_bp.route("/assessment/result/<int:attempt_id>")
@login_required
def view_result(attempt_id):
    """
    Show score, topic-wise performance and weak topics for one attempt.
    Only the owner of the attempt may view it.
    """
    user_id = get_current_user_id()
    attempt = get_attempt_by_id(attempt_id)
    if not attempt:
        abort(404)
    if attempt["user_id"] != user_id:
        abort(403)

    result_data = get_result_for_attempt(attempt_id)
    if not result_data:
        flash("Result data not found for this attempt.", "warning")
        return redirect(url_for("assessment.history"))

    return render_template(
        "assessment_result.html",
        attempt=attempt,
        result=result_data,
        threshold=WEAK_TOPIC_THRESHOLD,
    )


# ---------------------------------------------------------------------------
# Review answers
# ---------------------------------------------------------------------------

@assessment_bp.route("/assessment/review/<int:attempt_id>")
@login_required
def review_answers(attempt_id):
    """
    Show each question with the student's answer, the correct answer
    and the explanation. Only the attempt owner may view this.
    """
    user_id = get_current_user_id()
    attempt = get_attempt_by_id(attempt_id)
    if not attempt:
        abort(404)
    if attempt["user_id"] != user_id:
        abort(403)

    responses = get_responses_for_attempt(attempt_id)
    return render_template(
        "assessment_review.html",
        attempt=attempt,
        responses=responses,
    )


# ---------------------------------------------------------------------------
# History
# ---------------------------------------------------------------------------

@assessment_bp.route("/assessment/history")
@login_required
def history():
    """Show the logged-in user's previous assessment attempts."""
    user_id = get_current_user_id()
    attempts = get_attempts_by_user(user_id)
    return render_template("assessment_history.html", attempts=attempts)
