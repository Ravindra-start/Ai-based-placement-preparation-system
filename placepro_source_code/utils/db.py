"""
utils/db.py
-----------
Database connection helper using PyMySQL.
Provides a simple get_db() / close_db() pattern compatible with
Flask's application context, without requiring flask-mysqldb.
"""

import pymysql
import pymysql.cursors
from flask import g, current_app


def get_db():
    """
    Return a database connection bound to the current Flask application context.
    Creates a new connection if one does not already exist for this request.
    """
    if "db" not in g:
        g.db = pymysql.connect(
            host=current_app.config["MYSQL_HOST"],
            port=current_app.config["MYSQL_PORT"],
            user=current_app.config["MYSQL_USER"],
            password=current_app.config["MYSQL_PASSWORD"],
            database=current_app.config["MYSQL_DB"],
            charset="utf8mb4",
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=False,
        )
    return g.db


def close_db(e=None):
    """Close the database connection at end of request."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_app(app):
    """Register teardown handler with the Flask app."""
    app.teardown_appcontext(close_db)
