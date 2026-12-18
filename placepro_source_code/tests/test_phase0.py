"""
tests/test_phase0.py
--------------------
Phase 0 — Automated test suite for the
AI-Based Placement Preparation and Career Recommendation System.

Tests are run against a LIVE MySQL test database (placement_db).
Ensure the .env file is configured and the database schema has been applied
before executing these tests.

Run:
    python -m pytest tests/test_phase0.py -v
OR:
    python tests/test_phase0.py
"""

import sys
import os
import unittest

# Allow imports from the project root
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from config import TestingConfig


# ---------------------------------------------------------------------------
# Test configuration — overrides the database with the same DB but in
# testing mode.  Swap MYSQL_DB to a separate test database if preferred.
# ---------------------------------------------------------------------------

class Phase0Tests(unittest.TestCase):
    """Integration tests that use the Flask test client and a real MySQL connection."""

    # ------------------------------------------------------------------
    # Setup / Teardown
    # ------------------------------------------------------------------

    @classmethod
    def setUpClass(cls):
        """Create the Flask test application once for all tests."""
        cls.app = create_app(TestingConfig)
        # use_cookies=True ensures the session cookie persists across requests
        cls.client = cls.app.test_client(use_cookies=True)
        cls.app.config["SESSION_COOKIE_SAMESITE"] = None
        cls.app_ctx = cls.app.app_context()
        cls.app_ctx.push()

        # Clean up any leftover test user from a previous run
        cls._delete_test_user("testuser_phase0@example.com", "VTTEST001")

    @classmethod
    def tearDownClass(cls):
        """Remove test data and close the app context."""
        cls._delete_test_user("testuser_phase0@example.com", "VTTEST001")
        cls.app_ctx.pop()

    @classmethod
    def _delete_test_user(cls, email, student_id):
        """Helper: remove a test user and their profile from the database."""
        try:
            from utils.db import get_db
            db = get_db()
            with db.cursor() as cur:
                # Cascading FK will delete the profile too
                cur.execute("DELETE FROM users WHERE email = %s OR student_id = %s",
                            (email, student_id))
            db.commit()
        except Exception:
            pass  # DB may not be available; handled gracefully in individual tests

    # ------------------------------------------------------------------
    # Helper
    # ------------------------------------------------------------------

    def _register(self, name="Test User", email="testuser_phase0@example.com",
                  student_id="VTTEST001", password="testpass123", confirm=None):
        """POST to /register and return the response."""
        return self.client.post("/register", data={
            "name":             name,
            "email":            email,
            "student_id":       student_id,
            "password":         password,
            "confirm_password": confirm if confirm is not None else password,
        }, follow_redirects=True)

    def _login(self, email="testuser_phase0@example.com", password="testpass123"):
        """POST to /login and return the response."""
        return self.client.post("/login", data={
            "email":    email,
            "password": password,
        }, follow_redirects=True)

    def _logout(self):
        return self.client.get("/logout", follow_redirects=True)

    # ------------------------------------------------------------------
    # TEST 1 — Register a new user
    # ------------------------------------------------------------------

    def test_01_register_new_user(self):
        """T01 — Register a valid new user; expect redirect to login with success message."""
        resp = self._register()
        self.assertEqual(resp.status_code, 200,
                         f"T01 FAIL: Expected status 200, got {resp.status_code}")
        body = resp.data.decode()
        self.assertIn("Registration successful", body,
                      "T01 FAIL: 'Registration successful' not found in response.")
        print("T01 PASS — Register new user")

    # ------------------------------------------------------------------
    # TEST 2 — Duplicate email registration
    # ------------------------------------------------------------------

    def test_02_duplicate_email(self):
        """T02 — Attempt to register with the same email; expect an error message."""
        resp = self._register(student_id="VTTEST002")  # different student_id, same email
        self.assertEqual(resp.status_code, 200,
                         f"T02 FAIL: Expected status 200, got {resp.status_code}")
        body = resp.data.decode()
        self.assertIn("already registered", body,
                      "T02 FAIL: Duplicate email error message not found.")
        print("T02 PASS — Duplicate email rejected")

    # ------------------------------------------------------------------
    # TEST 3 — Login with correct credentials
    # ------------------------------------------------------------------

    def test_03_login_correct(self):
        """T03 — Log in with valid credentials; expect dashboard."""
        resp = self._login()
        self.assertEqual(resp.status_code, 200,
                         f"T03 FAIL: Expected status 200, got {resp.status_code}")
        body = resp.data.decode()
        self.assertIn("Welcome back", body,
                      "T03 FAIL: 'Welcome back' not found after successful login.")
        print("T03 PASS — Login with correct credentials")

    # ------------------------------------------------------------------
    # TEST 4 — Login with incorrect credentials
    # ------------------------------------------------------------------

    def test_04_login_incorrect(self):
        """T04 — Log in with wrong password; expect error message."""
        self._logout()
        resp = self._login(password="wrongpassword999")
        self.assertEqual(resp.status_code, 200,
                         f"T04 FAIL: Expected status 200, got {resp.status_code}")
        body = resp.data.decode()
        self.assertIn("Invalid email or password", body,
                      "T04 FAIL: Error message not shown for bad credentials.")
        print("T04 PASS — Login with incorrect credentials rejected")

    # ------------------------------------------------------------------
    # TEST 5 — Create student profile
    # ------------------------------------------------------------------

    def test_05_create_profile(self):
        """T05 — Create a student profile after login."""
        self._login()
        resp = self.client.post("/profile/edit", data={
            "student_id":        "VTTEST001",
            "department":        "Computer Science and Design",
            "university":        "Vel Tech University",
            "education":         "B.Tech",
            "skills":            "Python, Machine Learning",
            "interests":         "AI, Data Science",
            "career_preference": "Software Engineer",
        }, follow_redirects=True)
        self.assertEqual(resp.status_code, 200,
                         f"T05 FAIL: Expected status 200, got {resp.status_code}")
        body = resp.data.decode()
        self.assertIn("Profile updated successfully", body,
                      "T05 FAIL: 'Profile updated successfully' not found.")
        print("T05 PASS — Student profile created")

    # ------------------------------------------------------------------
    # TEST 6 — Edit student profile
    # ------------------------------------------------------------------

    def test_06_edit_profile(self):
        """T06 — Edit existing profile fields."""
        resp = self.client.post("/profile/edit", data={
            "student_id":        "VTTEST001",
            "department":        "Computer Science and Design",
            "university":        "Vel Tech Rangarajan Dr. Sagunthala R&D Institute",
            "education":         "B.Tech CSE — 2025",
            "skills":            "Python, Java, SQL, Machine Learning",
            "interests":         "AI, Cloud Computing",
            "career_preference": "Data Scientist",
        }, follow_redirects=True)
        self.assertEqual(resp.status_code, 200,
                         f"T06 FAIL: Expected status 200, got {resp.status_code}")
        body = resp.data.decode()
        self.assertIn("Profile updated successfully", body,
                      "T06 FAIL: 'Profile updated successfully' not found after edit.")
        print("T06 PASS — Student profile edited")

    # ------------------------------------------------------------------
    # TEST 7 — Logout
    # ------------------------------------------------------------------

    def test_07_logout(self):
        """T07 — Log out; expect redirect to login page."""
        resp = self._logout()
        self.assertEqual(resp.status_code, 200,
                         f"T07 FAIL: Expected status 200, got {resp.status_code}")
        body = resp.data.decode()
        self.assertIn("logged out", body.lower(),
                      "T07 FAIL: Logout confirmation not found.")
        print("T07 PASS — Logout successful")

    # ------------------------------------------------------------------
    # TEST 8 — Access protected page without login
    # ------------------------------------------------------------------

    def test_08_protected_page_no_login(self):
        """T08 — Access /dashboard without a session; expect redirect to login."""
        resp = self.client.get("/dashboard", follow_redirects=True)
        self.assertEqual(resp.status_code, 200,
                         f"T08 FAIL: Expected status 200, got {resp.status_code}")
        body = resp.data.decode()
        # Should be on the login page or see a "log in" message
        self.assertTrue(
            "Sign In" in body or "log in" in body.lower() or "Login" in body,
            "T08 FAIL: Unauthenticated access to /dashboard was not redirected to login."
        )
        print("T08 PASS — Protected page blocked without login")


# ---------------------------------------------------------------------------
# Entry point for direct execution
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # Run with verbose output
    loader = unittest.TestLoader()
    loader.sortTestMethodsUsing = None  # Preserve definition order
    suite = loader.loadTestsFromTestCase(Phase0Tests)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)
