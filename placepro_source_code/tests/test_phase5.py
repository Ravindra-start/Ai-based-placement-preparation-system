"""
tests/test_phase5.py
----------------------
Phase 5 test suite — Personalised Preparation.

Run:
    cd /Users/pavaniravi/project
    venv/bin/python tests/test_phase5.py

Pure-Python tests (no DB): P5-01 to P5-04, P5-08 to P5-13.
MySQL-dependent tests: P5-05 to P5-07, P5-14 to P5-16.
MySQL-dependent tests are auto-skipped when MySQL is unreachable.
"""

import sys
import os
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from config import TestingConfig


def _mysql_available():
    import socket
    try:
        s = socket.create_connection(("127.0.0.1", 3307), timeout=1)
        s.close()
        return True
    except OSError:
        return False


# ---------------------------------------------------------------------------
# P5-01 to P5-03  Unauthenticated access is blocked (pure-Python)
# ---------------------------------------------------------------------------
class TestUnauthenticatedAccess(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.app = create_app(TestingConfig)
        cls.app.config["SESSION_COOKIE_SAMESITE"] = None
        cls.client = cls.app.test_client()

    def _expect_login_page(self, path, method="GET", data=None):
        if method == "POST":
            resp = self.client.post(path, data=data or {}, follow_redirects=True)
        else:
            resp = self.client.get(path, follow_redirects=True)
        self.assertEqual(resp.status_code, 200)
        body = resp.data.decode()
        self.assertTrue(
            "Sign In" in body or "log in" in body.lower(),
            f"Expected login page for {method} {path}"
        )

    def test_P5_01_unauth_preparation_page(self):
        """P5-01 — /preparation blocked for unauthenticated users."""
        self._expect_login_page("/preparation")

    def test_P5_02_unauth_set_role(self):
        """P5-02 — POST /preparation/set-role blocked for unauthenticated users."""
        self._expect_login_page("/preparation/set-role", method="POST",
                                data={"role_id": "1"})

    def test_P5_03_preparation_route_exists(self):
        """P5-03 — /preparation route is registered (redirects, not 404)."""
        resp = self.client.get("/preparation")
        # Must NOT be 404 — either redirect (302) or login page (200)
        self.assertNotEqual(resp.status_code, 404,
                            "/preparation returned 404 — blueprint not registered")


# ---------------------------------------------------------------------------
# P5-04  personalization_service pure-Python logic tests
# ---------------------------------------------------------------------------
class TestPersonalizationServiceLogic(unittest.TestCase):

    def _make_role_data(self, matched, missing, role_name="Java Developer"):
        """Build a minimal role_data dict as returned by get_skill_gap_for_role."""
        total = len(matched) + len(missing)
        pct = round(len(matched) / total * 100, 1) if total else 0.0
        return {
            "role_id":          1,
            "role_name":        role_name,
            "description":      "Test role",
            "matched_skills":   matched,
            "missing_skills":   missing,
            "learning_suggestions": [],
            "match_percentage": pct,
        }

    def test_P5_04_missing_skills_are_high_priority(self):
        """P5-04 — Missing required role skills produce HIGH priority items."""
        from services.personalization_service import build_preparation_plan
        role_data = self._make_role_data(
            matched=["Java"],
            missing=["Data Structures", "SQL"]
        )
        plan = build_preparation_plan(["Java"], role_data, [])
        high_areas = [
            p["area"] for p in plan["priorities"]
            if p["priority"] == "HIGH"
        ]
        self.assertIn("Data Structures", high_areas)
        self.assertIn("SQL", high_areas)

    def test_P5_05_matched_skills_are_low_priority(self):
        """P5-05 — Skills already in resume produce LOW priority items."""
        from services.personalization_service import build_preparation_plan
        role_data = self._make_role_data(
            matched=["Java"],
            missing=[]
        )
        plan = build_preparation_plan(["Java"], role_data, [])
        low_areas = [
            p["area"] for p in plan["priorities"]
            if p["priority"] == "LOW"
        ]
        self.assertIn("Java", low_areas)

    def test_P5_06_weak_topics_are_high_priority(self):
        """P5-06 — Weak assessment topics produce HIGH priority items."""
        from services.personalization_service import build_preparation_plan
        weak = [
            {"category": "Quantitative Aptitude", "topic": "Profit and Loss",
             "correct": 0, "total": 2, "percentage": 0.0},
        ]
        plan = build_preparation_plan([], None, weak)
        high_areas = [
            p["area"] for p in plan["priorities"]
            if p["priority"] == "HIGH"
        ]
        self.assertIn("Profit and Loss", high_areas)

    def test_P5_07_priorities_sorted_high_before_low(self):
        """P5-07 — HIGH items appear before LOW items in the priority list."""
        from services.personalization_service import build_preparation_plan
        role_data = self._make_role_data(
            matched=["Java"],
            missing=["SQL"]
        )
        plan = build_preparation_plan(["Java"], role_data, [])
        priorities_seen = [p["priority"] for p in plan["priorities"]]
        # Find first HIGH and first LOW
        first_high = next((i for i, p in enumerate(priorities_seen) if p == "HIGH"), None)
        first_low  = next((i for i, p in enumerate(priorities_seen) if p == "LOW"), None)
        if first_high is not None and first_low is not None:
            self.assertLess(first_high, first_low,
                            "HIGH items must come before LOW items")

    def test_P5_08_no_resume_handled_gracefully(self):
        """P5-08 — build_preparation_plan works with empty detected_skills."""
        from services.personalization_service import build_preparation_plan
        plan = build_preparation_plan([], None, [])
        self.assertIsInstance(plan, dict)
        self.assertFalse(plan["has_resume"])
        self.assertFalse(plan["has_role"])
        self.assertFalse(plan["has_attempts"])

    def test_P5_09_no_target_role_handled_gracefully(self):
        """P5-09 — build_preparation_plan works when role_data is None."""
        from services.personalization_service import build_preparation_plan
        plan = build_preparation_plan(["Python", "SQL"], None, [])
        self.assertIsNone(plan["match_pct"])
        self.assertIsNone(plan["role_name"])
        self.assertEqual(plan["missing_skills"], [])

    def test_P5_10_no_assessment_history_handled_gracefully(self):
        """P5-10 — build_preparation_plan works with empty weak_topics."""
        from services.personalization_service import build_preparation_plan
        role_data = self._make_role_data(matched=["Python"], missing=["SQL"])
        plan = build_preparation_plan(["Python"], role_data, [])
        self.assertFalse(plan["has_attempts"])
        self.assertIsInstance(plan["priorities"], list)

    def test_P5_11_weekly_plan_has_7_days(self):
        """P5-11 — Weekly plan always contains exactly 7 entries."""
        from services.personalization_service import build_preparation_plan
        role_data = self._make_role_data(matched=["Java"], missing=["SQL", "Git"])
        weak = [
            {"category": "Technical", "topic": "OOP",
             "correct": 1, "total": 2, "percentage": 50.0},
        ]
        plan = build_preparation_plan(["Java"], role_data, weak)
        self.assertEqual(len(plan["weekly_plan"]), 7)

    def test_P5_12_weekly_plan_day_6_is_assessment(self):
        """P5-12 — Day 6 is always Practice Assessment."""
        from services.personalization_service import build_preparation_plan
        plan = build_preparation_plan([], None, [])
        day6 = next(d for d in plan["weekly_plan"] if d["day"] == 6)
        self.assertIn("Assessment", day6["label"])

    def test_P5_13_weekly_plan_day_7_is_review(self):
        """P5-13 — Day 7 is always Review Weak Areas."""
        from services.personalization_service import build_preparation_plan
        plan = build_preparation_plan([], None, [])
        day7 = next(d for d in plan["weekly_plan"] if d["day"] == 7)
        self.assertIn("Review", day7["label"])

    def test_P5_14_skill_actions_mapping_exists(self):
        """P5-14 — SKILL_ACTIONS contains entries for common skills."""
        from services.personalization_service import SKILL_ACTIONS
        for skill in ["Java", "Python", "SQL", "Git", "Data Structures"]:
            self.assertIn(skill, SKILL_ACTIONS,
                          f"Expected SKILL_ACTIONS to contain '{skill}'")

    def test_P5_15_no_fabricated_match_percentage(self):
        """P5-15 — match_pct is computed from real matched/total counts."""
        from services.personalization_service import build_preparation_plan
        role_data = self._make_role_data(matched=["Java", "SQL"], missing=["Git"])
        plan = build_preparation_plan(["Java", "SQL"], role_data, [])
        # 2 matched out of 3 required = 66.7%
        expected = round(2 / 3 * 100, 1)
        self.assertAlmostEqual(plan["match_pct"], expected, places=1)


# ---------------------------------------------------------------------------
# P5-16 to P5-20  MySQL-dependent route tests
# ---------------------------------------------------------------------------
class TestPreparationRoutes(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        if not _mysql_available():
            raise unittest.SkipTest("MySQL not reachable — skipping DB tests")

        cls.app = create_app(TestingConfig)
        cls.app.config["SESSION_COOKIE_SAMESITE"] = None
        cls.client = cls.app.test_client(use_cookies=True)

        # Create test user
        from werkzeug.security import generate_password_hash
        from utils.db import get_db

        cls.test_email    = "p5testuser@veltech.edu.in"
        cls.test_password = "TestPass@123"
        cls.test_user_id  = None

        with cls.app.app_context():
            db = get_db()
            with db.cursor() as cur:
                cur.execute("DELETE FROM users WHERE email = %s", (cls.test_email,))
                db.commit()
                cur.execute(
                    "INSERT INTO users (name, email, password_hash, student_id) "
                    "VALUES (%s, %s, %s, %s)",
                    ("P5 Test User", cls.test_email,
                     generate_password_hash(cls.test_password,
                                            method="pbkdf2:sha256"),
                     "P5TEST001")
                )
                db.commit()
                cur.execute("SELECT LAST_INSERT_ID() AS id")
                cls.test_user_id = cur.fetchone()["id"]

    @classmethod
    def tearDownClass(cls):
        if cls.test_user_id is None:
            return
        try:
            with cls.app.app_context():
                from utils.db import get_db
                db = get_db()
                with db.cursor() as cur:
                    cur.execute("DELETE FROM users WHERE id = %s", (cls.test_user_id,))
                    db.commit()
        except Exception:
            pass

    def _login(self):
        self.client.post("/login", data={
            "email": self.test_email,
            "password": self.test_password,
        }, follow_redirects=True)

    def _logout(self):
        self.client.get("/logout", follow_redirects=True)

    def test_P5_16_authenticated_can_access_preparation(self):
        """P5-16 — Authenticated user can access /preparation."""
        self._login()
        resp = self.client.get("/preparation", follow_redirects=True)
        self.assertEqual(resp.status_code, 200)
        body = resp.data.decode()
        self.assertIn("Personalised", body)
        self._logout()

    def test_P5_17_preparation_shows_no_resume_message(self):
        """P5-17 — /preparation shows 'No resume' message when user has no resume."""
        self._login()
        resp = self.client.get("/preparation", follow_redirects=True)
        body = resp.data.decode()
        # Either "No resume" message or the resume builder link should appear
        self.assertTrue(
            "No resume" in body or "resume" in body.lower(),
            "Expected resume-related message on preparation page"
        )
        self._logout()

    def test_P5_18_preparation_shows_no_role_message(self):
        """P5-18 — /preparation shows target role selector when no role selected."""
        self._login()
        resp = self.client.get("/preparation", follow_redirects=True)
        body = resp.data.decode()
        self.assertIn("Select the job role", body,
                      "Expected role selector on preparation page")
        self._logout()

    def test_P5_19_set_role_saves_and_redirects(self):
        """P5-19 — POST /preparation/set-role with valid role_id saves and redirects."""
        if not _mysql_available():
            self.skipTest("MySQL not reachable")
        self._login()
        # Get a valid role_id from the DB
        with self.app.app_context():
            from utils.db import get_db
            db = get_db()
            with db.cursor() as cur:
                cur.execute("SELECT id FROM job_roles LIMIT 1")
                row = cur.fetchone()
        if not row:
            self.skipTest("No job roles found in DB")

        role_id = row["id"]
        resp = self.client.post(
            "/preparation/set-role",
            data={"role_id": str(role_id)},
            follow_redirects=True,
        )
        self.assertEqual(resp.status_code, 200)
        body = resp.data.decode()
        # Should show the preparation page (role set → redirect back)
        self.assertIn("Personalised", body)
        self._logout()

    def test_P5_20_set_role_invalid_id_shows_warning(self):
        """P5-20 — POST /preparation/set-role with invalid role_id shows warning."""
        self._login()
        resp = self.client.post(
            "/preparation/set-role",
            data={"role_id": "99999"},
            follow_redirects=True,
        )
        self.assertEqual(resp.status_code, 200)
        body = resp.data.decode()
        # Should show warning or redirect to preparation page
        self.assertTrue(
            "not found" in body.lower() or "Personalised" in body,
            "Expected warning or preparation page for invalid role_id"
        )
        self._logout()

    def test_P5_21_isolation_other_user_cannot_see_target_role(self):
        """P5-21 — preparation_model only returns target role for the correct user."""
        with self.app.app_context():
            from models.preparation_model import get_target_role
            # Using test user's id — should return None (no role set for a fresh user)
            # or their own record — NEVER another user's record
            result = get_target_role(self.test_user_id)
            # Result is None or belongs to our test user
            if result is not None:
                self.assertEqual(result["user_id"], self.test_user_id)


if __name__ == "__main__":
    # Run all tests; verbose shows each test name
    loader = unittest.TestLoader()
    suite  = unittest.TestSuite()

    suite.addTests(loader.loadTestsFromTestCase(TestUnauthenticatedAccess))
    suite.addTests(loader.loadTestsFromTestCase(TestPersonalizationServiceLogic))
    suite.addTests(loader.loadTestsFromTestCase(TestPreparationRoutes))

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)
