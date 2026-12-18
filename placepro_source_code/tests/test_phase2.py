"""
tests/test_phase2.py
--------------------
Phase 2 — Resume Builder test suite.

Tests are run against a LIVE MySQL database (placement_db).
Ensure MySQL is running and .env is configured before executing.

Run:
    python tests/test_phase2.py
OR:
    python -m pytest tests/test_phase2.py -v
"""

import sys
import os
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from config import TestingConfig


# ---------------------------------------------------------------------------
# Shared sample data
# ---------------------------------------------------------------------------

RESUME_DATA = {
    "resume_title":     "Test Resume",
    "full_name":        "Test Student Phase2",
    "email":            "testphase2@example.com",
    "phone":            "9876543210",
    "linkedin":         "linkedin.com/in/testphase2",
    "career_objective": "Seeking a software engineering role.",
    "education":        "B.Tech CSE — Vel Tech University (2025)",
    "technical_skills": "Python, Flask, MySQL, HTML",
    "projects":         "Project: PlacePro\nTech: Flask, MySQL",
    "certifications":   "Python — Coursera (2024)",
    "achievements":     "1st Place — College Hackathon 2024",
    "interests":        "AI, Open Source",
}

EDITED_RESUME_DATA = dict(RESUME_DATA)
EDITED_RESUME_DATA["career_objective"] = "Updated objective for editing test."
EDITED_RESUME_DATA["technical_skills"] = "Python, Flask, MySQL, HTML, JavaScript"


class Phase2Tests(unittest.TestCase):
    """Integration tests for the Resume Builder (Phase 2)."""

    # ------------------------------------------------------------------
    # Setup / Teardown
    # ------------------------------------------------------------------

    @classmethod
    def setUpClass(cls):
        cls.app = create_app(TestingConfig)
        cls.client = cls.app.test_client(use_cookies=True)
        cls.app.config["SESSION_COOKIE_SAMESITE"] = None
        cls.app_ctx = cls.app.app_context()
        cls.app_ctx.push()

        # Clean up residual test data from previous runs
        cls._delete_test_user("testphase2@example.com", "VTPHASE2")
        cls._delete_test_user("testphase2b@example.com", "VTPHASE2B")

    @classmethod
    def tearDownClass(cls):
        cls._delete_test_user("testphase2@example.com", "VTPHASE2")
        cls._delete_test_user("testphase2b@example.com", "VTPHASE2B")
        cls.app_ctx.pop()

    @classmethod
    def _delete_test_user(cls, email, student_id):
        """Remove a test user (cascade deletes profile and resume)."""
        try:
            from utils.db import get_db
            db = get_db()
            with db.cursor() as cur:
                cur.execute(
                    "DELETE FROM users WHERE email = %s OR student_id = %s",
                    (email, student_id)
                )
            db.commit()
        except Exception:
            pass

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _register(self, name="Phase2 Student",
                  email="testphase2@example.com",
                  student_id="VTPHASE2",
                  password="securepass1"):
        return self.client.post("/register", data={
            "name":             name,
            "email":            email,
            "student_id":       student_id,
            "password":         password,
            "confirm_password": password,
        }, follow_redirects=True)

    def _login(self, email="testphase2@example.com", password="securepass1"):
        return self.client.post("/login", data={
            "email": email, "password": password
        }, follow_redirects=True)

    def _logout(self):
        return self.client.get("/logout", follow_redirects=True)

    def _save_resume(self, data=None):
        return self.client.post(
            "/resume-builder",
            data=data or RESUME_DATA,
            follow_redirects=True,
        )

    # ------------------------------------------------------------------
    # TEST P2-01 — Unauthenticated access to Resume Builder is blocked
    # ------------------------------------------------------------------

    def test_p201_unauth_resume_builder(self):
        """P2-01 — Accessing /resume-builder without login → redirected to login."""
        self._logout()
        resp = self.client.get("/resume-builder", follow_redirects=True)
        self.assertEqual(resp.status_code, 200)
        body = resp.data.decode()
        self.assertTrue(
            "Sign In" in body or "log in" in body.lower(),
            "P2-01 FAIL: Unauthenticated access not redirected to login."
        )
        print("P2-01 PASS — Unauthenticated access to /resume-builder blocked")

    # ------------------------------------------------------------------
    # TEST P2-02 — Unauthenticated access to Resume Preview is blocked
    # ------------------------------------------------------------------

    def test_p202_unauth_resume_preview(self):
        """P2-02 — Accessing /resume-preview without login → redirected to login."""
        resp = self.client.get("/resume-preview", follow_redirects=True)
        self.assertEqual(resp.status_code, 200)
        body = resp.data.decode()
        self.assertTrue(
            "Sign In" in body or "log in" in body.lower(),
            "P2-02 FAIL: Unauthenticated /resume-preview not blocked."
        )
        print("P2-02 PASS — Unauthenticated access to /resume-preview blocked")

    # ------------------------------------------------------------------
    # TEST P2-03 — Logged-in user can open Resume Builder
    # ------------------------------------------------------------------

    def test_p203_open_resume_builder(self):
        """P2-03 — Logged-in user opens Resume Builder form."""
        self._register()
        resp = self._login()
        resp = self.client.get("/resume-builder")
        self.assertEqual(resp.status_code, 200)
        body = resp.data.decode()
        self.assertIn("Resume Builder", body,
                      "P2-03 FAIL: Resume Builder page not returned.")
        print("P2-03 PASS — Logged-in user can open Resume Builder")

    # ------------------------------------------------------------------
    # TEST P2-04 — Form is pre-filled with profile data
    # ------------------------------------------------------------------

    def test_p204_profile_prefill(self):
        """P2-04 — Resume Builder form is pre-filled from student profile."""
        # Create a profile first
        self.client.post("/profile/edit", data={
            "student_id":        "VTPHASE2",
            "department":        "Computer Science and Design",
            "university":        "Vel Tech University",
            "education":         "B.Tech CSE",
            "skills":            "Python, Flask",
            "interests":         "AI, Web Dev",
            "career_preference": "Software Engineer",
        }, follow_redirects=True)

        resp = self.client.get("/resume-builder")
        self.assertEqual(resp.status_code, 200)
        body = resp.data.decode()
        # Name and email from the user record should be present in the form
        self.assertIn("testphase2@example.com", body,
                      "P2-04 FAIL: Email not pre-filled from user record.")
        print("P2-04 PASS — Resume Builder pre-filled with profile data")

    # ------------------------------------------------------------------
    # TEST P2-05 — Resume can be created (saved for first time)
    # ------------------------------------------------------------------

    def test_p205_create_resume(self):
        """P2-05 — Submitting the resume form for the first time creates a record."""
        resp = self._save_resume()
        self.assertEqual(resp.status_code, 200)
        body = resp.data.decode()
        self.assertIn("Resume created successfully", body,
                      "P2-05 FAIL: 'Resume created successfully' message not found.")
        print("P2-05 PASS — Resume created successfully")

    # ------------------------------------------------------------------
    # TEST P2-06 — Saved resume can be retrieved / previewed
    # ------------------------------------------------------------------

    def test_p206_retrieve_resume(self):
        """P2-06 — After saving, resume preview shows the saved data."""
        resp = self.client.get("/resume-preview")
        self.assertEqual(resp.status_code, 200)
        body = resp.data.decode()
        self.assertIn("Test Student Phase2", body,
                      "P2-06 FAIL: Student name not found in preview.")
        self.assertIn("Seeking a software engineering role", body,
                      "P2-06 FAIL: Career objective not found in preview.")
        print("P2-06 PASS — Saved resume retrieved and displayed in preview")

    # ------------------------------------------------------------------
    # TEST P2-07 — Resume can be edited / updated
    # ------------------------------------------------------------------

    def test_p207_edit_resume(self):
        """P2-07 — Submitting the form again updates the existing resume."""
        resp = self._save_resume(data=EDITED_RESUME_DATA)
        self.assertEqual(resp.status_code, 200)
        body = resp.data.decode()
        self.assertIn("Resume updated successfully", body,
                      "P2-07 FAIL: 'Resume updated successfully' message not found.")

        # Confirm the edited value is in the preview
        preview = self.client.get("/resume-preview")
        self.assertIn("Updated objective for editing test", preview.data.decode(),
                      "P2-07 FAIL: Edited career objective not found in preview.")
        print("P2-07 PASS — Resume edited and updated successfully")

    # ------------------------------------------------------------------
    # TEST P2-08 — Submitting empty required fields shows an error
    # ------------------------------------------------------------------

    def test_p208_validation_empty_name(self):
        """P2-08 — Submitting form with blank full_name shows a validation error."""
        bad_data = dict(RESUME_DATA)
        bad_data["full_name"] = ""
        resp = self._save_resume(data=bad_data)
        self.assertEqual(resp.status_code, 200)
        body = resp.data.decode()
        self.assertIn("Full name is required", body,
                      "P2-08 FAIL: Validation error for empty name not shown.")
        print("P2-08 PASS — Validation rejects empty full name")

    # ------------------------------------------------------------------
    # TEST P2-09 — Preview redirects to builder when no resume exists
    # ------------------------------------------------------------------

    def test_p209_preview_no_resume(self):
        """P2-09 — Accessing /resume-preview with no saved resume redirects to builder."""
        # Register and login as a brand-new user with no resume
        self._logout()
        self._register(
            name="Phase2 B Student",
            email="testphase2b@example.com",
            student_id="VTPHASE2B",
        )
        self._login(email="testphase2b@example.com")
        resp = self.client.get("/resume-preview", follow_redirects=True)
        self.assertEqual(resp.status_code, 200)
        body = resp.data.decode()
        self.assertIn("Resume Builder", body,
                      "P2-09 FAIL: Preview with no resume should redirect to builder.")
        print("P2-09 PASS — /resume-preview redirects to builder when no resume exists")

    # ------------------------------------------------------------------
    # TEST P2-10 — User A cannot access User B's resume via URL manipulation
    # ------------------------------------------------------------------

    def test_p210_own_resume_isolation(self):
        """P2-10 — Each user sees only their own resume; /resume-preview is user-scoped."""
        # User B currently has no resume; they should NOT see User A's resume in preview
        # (since /resume-preview only fetches by session user_id)
        resp = self.client.get("/resume-preview", follow_redirects=True)
        body = resp.data.decode()
        # User A's name should NOT appear for User B
        self.assertNotIn(
            "Test Student Phase2", body,
            "P2-10 FAIL: User B can see User A's resume — isolation broken."
        )
        print("P2-10 PASS — Resume isolation confirmed: User B cannot see User A's resume")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    loader = unittest.TestLoader()
    loader.sortTestMethodsUsing = None   # preserve definition order
    suite = loader.loadTestsFromTestCase(Phase2Tests)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)
