"""
utils/validators.py
-------------------
Common validation helpers used across routes.
"""

import re


def is_valid_email(email):
    """Return True if email matches a basic RFC-5322-style pattern."""
    pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    return re.match(pattern, email) is not None


def is_strong_password(password):
    """
    Minimum password requirements:
      - At least 6 characters.
    (Can be tightened in a later phase.)
    """
    return len(password) >= 6


def sanitise_string(value, max_length=255):
    """Strip whitespace and truncate to max_length."""
    if not value:
        return ""
    return str(value).strip()[:max_length]
