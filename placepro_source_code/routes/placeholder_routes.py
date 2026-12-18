"""
routes/placeholder_routes.py
----------------------------
Placeholder routes for modules not yet implemented.

NOTE (Phase 7):
- 'performance' was removed — Assessment History (/assessment/history) is the
  real performance analytics page (Phase 4, fully implemented).
- 'settings' was removed from the sidebar — no Settings feature exists in this
  project. The route is kept here only so that any direct URL visits don't 500,
  but the sidebar link has been removed.
"""

from flask import Blueprint, render_template
from utils.auth import login_required

placeholder_bp = Blueprint("placeholder", __name__)


MODULES = {
    "settings": {"title": "Settings", "phase": "a future release"},
}


def _make_placeholder_view(module_key):
    """Return a view function for the given module key."""
    @login_required
    def view():
        info = MODULES[module_key]
        return render_template(
            "placeholder.html",
            module_title=info["title"],
            planned_phase=info["phase"],
        )
    view.__name__ = module_key
    return view


# Register one route per placeholder module
for key, info in MODULES.items():
    placeholder_bp.add_url_rule(
        f"/{key.replace('_', '-')}",
        endpoint=key,
        view_func=_make_placeholder_view(key),
    )

