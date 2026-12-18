"""
routes/dashboard_routes.py
--------------------------
Main dashboard — the first page seen after login.
"""

from flask import Blueprint, render_template
from models.user_model import get_user_by_id
from models.profile_model import get_profile_by_user_id, calculate_completion
from utils.auth import login_required, get_current_user_id

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/dashboard")
@login_required
def dashboard():
    """Render the main dashboard page."""
    user_id    = get_current_user_id()
    user       = get_user_by_id(user_id)
    profile    = get_profile_by_user_id(user_id)
    completion = calculate_completion(user, profile)

    return render_template(
        "dashboard.html",
        user=user,
        profile=profile,
        completion=completion,
    )
