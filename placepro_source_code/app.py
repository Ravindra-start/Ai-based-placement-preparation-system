"""
app.py
------
Application factory and main entry point for the
AI-Based Placement Preparation and Career Recommendation System.

Usage:
    python app.py              (runs development server)
    flask run                  (alternative, set FLASK_APP=app.py)
"""

from flask import Flask, render_template
from config import get_config
import utils.db as db_utils


def create_app(config_class=None):
    """
    Create and configure the Flask application.
    Using an application factory makes the app easier to test and extend.
    """
    app = Flask(__name__)

    # Load configuration
    if config_class is None:
        config_class = get_config()
    app.config.from_object(config_class)

    # Register database teardown
    db_utils.init_app(app)

    # -------------------------------------------------------------------
    # Register blueprints (route modules)
    # -------------------------------------------------------------------
    from routes.auth_routes import auth_bp
    from routes.profile_routes import profile_bp
    from routes.dashboard_routes import dashboard_bp
    from routes.placeholder_routes import placeholder_bp
    from routes.resume_routes import resume_bp
    from routes.analyze_routes import analyze_bp
    from routes.assessment_routes import assessment_bp
    from routes.preparation_routes import preparation_bp
    from routes.chatbot_routes import chatbot_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(placeholder_bp)
    app.register_blueprint(resume_bp)
    app.register_blueprint(analyze_bp)
    app.register_blueprint(assessment_bp)
    app.register_blueprint(preparation_bp)
    app.register_blueprint(chatbot_bp)

    # -------------------------------------------------------------------
    # Custom error handlers
    # -------------------------------------------------------------------
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def internal_error(e):
        return render_template("errors/500.html"), 500

    @app.errorhandler(403)
    def forbidden(e):
        return render_template("errors/403.html"), 403

    return app


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)
