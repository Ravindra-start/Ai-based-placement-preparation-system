"""
config.py
---------
Central configuration for the Flask application.
Reads all sensitive values from environment variables via .env
"""

import os
from dotenv import load_dotenv

# Load .env file if it exists (development convenience)
load_dotenv()


class Config:
    """Base configuration shared by all environments."""

    # Flask secret key — must be a long, random string in production
    SECRET_KEY = os.environ.get("FLASK_SECRET_KEY", "dev-fallback-change-in-production")

    # MySQL connection settings
    MYSQL_HOST = os.environ.get("MYSQL_HOST", "localhost")
    MYSQL_PORT = int(os.environ.get("MYSQL_PORT", 3306))
    MYSQL_DB = os.environ.get("MYSQL_DATABASE", "placement_db")
    MYSQL_USER = os.environ.get("MYSQL_USER", "root")
    MYSQL_PASSWORD = os.environ.get("MYSQL_PASSWORD", "")
    MYSQL_CURSORCLASS = "DictCursor"  # Return rows as dicts instead of tuples

    # Session security
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"


class DevelopmentConfig(Config):
    """Development-specific configuration."""
    DEBUG = True
    TESTING = False


class TestingConfig(Config):
    """Testing-specific configuration."""
    DEBUG = True
    TESTING = True
    WTF_CSRF_ENABLED = False


class ProductionConfig(Config):
    """Production-specific configuration."""
    DEBUG = False
    TESTING = False
    SESSION_COOKIE_SECURE = True


# Map environment names to config classes
config_map = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}


def get_config():
    """Return the appropriate config class based on FLASK_ENV."""
    env = os.environ.get("FLASK_ENV", "development")
    return config_map.get(env, DevelopmentConfig)
