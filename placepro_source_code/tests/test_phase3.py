"""
tests/test_phase3.py
---------------------
Phase 3 test suite — Resume Analyzer, Job Recommendations, Skill Gap Analysis.

Run:
    cd /Users/pavaniravi/project
    venv/bin/python tests/test_phase3.py

Tests P3-01 to P3-13 require NO MySQL (pure-Python logic tests).
Tests P3-04, P3-05, P3-08, P3-09, P3-14, P3-15, P3-16 require MySQL on 127.0.0.1:3307.
MySQL-dependent tests are skipped automatically when MySQL is unreachable.
"""

import sys
import os
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from config import TestingConfig


# ---------------------------------------------------------------------------
# Helper: minimal resume dict
# ---------------------------------------------------------------------------
def _make_resume(**overrides):
    base = {
        "resume_id":        1,
        "user_id":          99,
        "resume_title":     "Test Resume",
        "full_name":        "Test User",
        "email":            "test@test.com",
        "phone":            "9999999999",
        "career_objective": "",
        "education":        "",
        "technical_skills": "",
        "projects":         "",
        "certifications":   "",
        "achievements":     "",
        "interests":        "",
    }
    base.update(overrides)
    return base


def _mysql_available():
    import socket
    try:
        s = socket.create_connection(("127.0.0.1", 3307), timeout=1)
        s.close()
        return True
    except OSError:
        return False


# ---------------------------------------------------------------------------
# P3-01 to P3-03  Unauthenticated access is blocked
# ---------------------------------------------------------------------------
class TestUnauthenticatedAccess(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.app = create_app(TestingConfig)
        cls.app.config["SESSION_COOKIE_SAMESITE"] = None
        cls.app.config["WTF_CSRF_ENABLED"] = False
        cls.client = cls.app.test_client()

    def _expect_redirect_to_login(self, path):
        # Follow redirects and verify the final page is the login page
        resp = self.client.get(path, follow_redirects=True)
        self.assertEqual(resp.status_code, 200,
                         f"Expected 200 (login page) for {path}, got {resp.status_code}")
        body = resp.data.decode()
        self.assertTrue(
            "Sign In" in body or "log in" in body.lower() or "Login" in body,
            f"Expected login page for {path}, but got different content"
        )

    def test_P3_01_unauth_resume_analyze(self):
        """P3-01 — /resume-analyze blocked for unauthenticated users."""
        self._expect_redirect_to_login("/resume-analyze")

    def test_P3_02_unauth_recommendations(self):
        """P3-02 — /recommendations blocked for unauthenticated users."""
        self._expect_redirect_to_login("/recommendations")

    def test_P3_03_unauth_skill_gap(self):
        """P3-03 — /skill-gap/1 blocked for unauthenticated users."""
        self._expect_redirect_to_login("/skill-gap/1")


# ---------------------------------------------------------------------------
# P3-06 to P3-07  Skill extraction (pure Python — no DB)
# ---------------------------------------------------------------------------
class TestSkillExtraction(unittest.TestCase):

    def setUp(self):
        from services.resume_analyzer_service import (
            extract_skills_from_resume, normalise_skill_list
        )
        self.extract = extract_skills_from_resume
        self.normalise = normalise_skill_list

    def test_P3_06_extract_known_skills(self):
        """P3-06 — Skill extraction returns correct skills for known resume text."""
        resume = _make_resume(technical_skills="Python, Flask, SQL, Git, OOP")
        result = self.extract(resume)
        detected = result["detected_skills"]
        for skill in ["Python", "Flask", "SQL", "Git", "OOP"]:
            self.assertIn(skill, detected, f"Expected '{skill}' in detected skills")
        self.assertGreater(result["skill_count"], 0)

    def test_P3_07a_normalise_html5(self):
        """P3-07a — 'HTML5' normalises to 'HTML'."""
        self.assertIn("HTML", self.normalise("HTML5"))

    def test_P3_07b_normalise_mysql_spaced(self):
        """P3-07b — 'My SQL' normalises to 'MySQL'."""
        self.assertIn("MySQL", self.normalise("My SQL"))

    def test_P3_07c_normalise_javascript(self):
        """P3-07c — 'java script' normalises to 'JavaScript'."""
        self.assertIn("JavaScript", self.normalise("java script"))

    def test_P3_07d_normalise_css3(self):
        """P3-07d — 'CSS3' normalises to 'CSS'."""
        self.assertIn("CSS", self.normalise("CSS3"))

    def test_P3_07e_normalise_oops(self):
        """P3-07e — 'OOPS' normalises to 'OOP'."""
        self.assertIn("OOP", self.normalise("OOPS"))

    def test_no_double_count(self):
        """Skills must not appear more than once even if matched by multiple patterns."""
        resume = _make_resume(technical_skills="MySQL My SQL mysql")
        result = self.extract(resume)
        self.assertEqual(result["detected_skills"].count("MySQL"), 1)

    def test_empty_resume_returns_empty(self):
        """Empty resume dict returns zero skills."""
        result = self.extract({})
        self.assertEqual(result["detected_skills"], [])
        self.assertEqual(result["skill_count"], 0)


# ---------------------------------------------------------------------------
# P3-10 to P3-13  Recommendation logic (pure Python — no DB)
# ---------------------------------------------------------------------------
class TestRecommendationLogic(unittest.TestCase):

    @staticmethod
    def _compute(detected, roles_skills):
        """Replicate compute_recommendations logic without hitting DB."""
        detected_set = set(s.lower() for s in detected)
        results = []
        for rid, (rname, required) in enumerate(roles_skills, start=1):
            matched = [s for s in required if s.lower() in detected_set]
            missing = [s for s in required if s.lower() not in detected_set]
            pct = round(len(matched) / len(required) * 100, 1)
            results.append({
                "role_id":          rid,
                "role_name":        rname,
                "required_skills":  required,
                "matched_skills":   matched,
                "missing_skills":   missing,
                "match_percentage": pct,
            })
        results.sort(key=lambda r: r["match_percentage"], reverse=True)
        return results

    def test_P3_10_perfect_match_100(self):
        """P3-10 — Python+SQL+Flask+OOP+Git gives 100% for Python Developer."""
        detected = ["Python", "SQL", "Git", "OOP", "Flask"]
        roles = [("Python Developer", ["Python", "SQL", "Git", "OOP", "Flask"])]
        result = self._compute(detected, roles)
        self.assertEqual(result[0]["match_percentage"], 100.0)

    def test_P3_11_matched_skills_correct(self):
        """P3-11 — Matched skills are correctly identified."""
        detected = ["Python", "SQL"]
        roles = [("Python Developer", ["Python", "SQL", "Git", "OOP", "Flask"])]
        result = self._compute(detected, roles)
        self.assertIn("Python", result[0]["matched_skills"])
        self.assertIn("SQL",    result[0]["matched_skills"])

    def test_P3_12_missing_skills_correct(self):
        """P3-12 — Missing skills are correctly identified."""
        detected = ["Python", "SQL"]
        roles = [("Python Developer", ["Python", "SQL", "Git", "OOP", "Flask"])]
        result = self._compute(detected, roles)
        self.assertIn("Git",   result[0]["missing_skills"])
        self.assertIn("OOP",   result[0]["missing_skills"])
        self.assertIn("Flask", result[0]["missing_skills"])

    def test_P3_13_sorted_highest_first(self):
        """P3-13 — Results sorted highest match percentage first."""
        detected = ["Python"]
        roles = [
            ("Role A", ["Java", "C++"]),
            ("Role B", ["Python", "SQL"]),
            ("Role C", ["Python"]),
        ]
        result = self._compute(detected, roles)
        pcts = [r["match_percentage"] for r in result]
        self.assertEqual(pcts, sorted(pcts, reverse=True))
        self.assertEqual(result[0]["role_name"], "Role C")

    def test_match_formula(self):
        """Match % = matched / required * 100, rounded to 1 decimal."""
        detected = ["Python", "SQL"]
        roles = [("Dev", ["Python", "SQL", "Git", "OOP"])]  # 2/4 = 50.0%
        result = self._compute(detected, roles)
        self.assertEqual(result[0]["match_percentage"], 50.0)

    def test_learning_suggestions_cover_all_skills(self):
        """LEARNING_SUGGESTIONS has an entry for every skill in SKILL_PATTERNS."""
        from services.resume_analyzer_service import SKILL_PATTERNS
        from services.recommendation_service import LEARNING_SUGGESTIONS
        for skill in SKILL_PATTERNS:
            self.assertIn(skill, LEARNING_SUGGESTIONS,
                          f"No learning suggestion for skill '{skill}'")


# ---------------------------------------------------------------------------
# Route / integration tests (require MySQL on 127.0.0.1:3307)
# ---------------------------------------------------------------------------
class TestAnalyzeRoutes(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        if not _mysql_available():
            raise unittest.SkipTest("MySQL not reachable on 127.0.0.1:3307 — skipping route tests")

        cls.app = create_app(TestingConfig)
        cls.app.config["SESSION_COOKIE_SAMESITE"] = None
        cls.app.config["WTF_CSRF_ENABLED"] = False
        cls.client = cls.app.test_client(use_cookies=True)
        cls._setup_test_user()

    @classmethod
    def _get_conn(cls):
        import pymysql
        return pymysql.connect(
            host=cls.app.config["MYSQL_HOST"],
            port=cls.app.config["MYSQL_PORT"],
            user=cls.app.config["MYSQL_USER"],
            password=cls.app.config["MYSQL_PASSWORD"],
            database=cls.app.config["MYSQL_DB"],
            cursorclass=pymysql.cursors.DictCursor,
        )

    @classmethod
    def _setup_test_user(cls):
        """Insert a test user + resume."""
        conn = cls._get_conn()
        cur = conn.cursor()
        # Clean up
        cur.execute("DELETE FROM resumes WHERE user_id IN (SELECT id FROM users WHERE email='p3test@veltech.edu.in')")
        cur.execute("DELETE FROM users WHERE email='p3test@veltech.edu.in'")
        conn.commit()

        from werkzeug.security import generate_password_hash
        hashed = generate_password_hash("Test@1234", method="pbkdf2:sha256")
        cur.execute(
            "INSERT INTO users (name, email, password_hash, student_id) VALUES (%s,%s,%s,%s)",
            ("Phase Three Tester", "p3test@veltech.edu.in", hashed, "P3TEST001")
        )
        conn.commit()
        cls.test_user_id = cur.lastrowid

        cur.execute(
            "INSERT INTO resumes (user_id, resume_title, full_name, email, phone, technical_skills, projects) "
            "VALUES (%s,%s,%s,%s,%s,%s,%s)",
            (cls.test_user_id, "P3 Test Resume", "Phase Three Tester",
             "p3test@veltech.edu.in", "9000000003",
             "Python, Flask, SQL, Git, OOP",
             "Built a web app using Python Flask and MySQL")
        )
        conn.commit()
        cur.close()
        conn.close()

    @classmethod
    def tearDownClass(cls):
        if not _mysql_available():
            return
        conn = cls._get_conn()
        cur = conn.cursor()
        cur.execute("DELETE FROM resumes WHERE user_id = %s", (cls.test_user_id,))
        cur.execute("DELETE FROM users WHERE id = %s", (cls.test_user_id,))
        conn.commit()
        cur.close()
        conn.close()

    def _login(self):
        self.client.post("/login",
                         data={"email": "p3test@veltech.edu.in", "password": "Test@1234"},
                         follow_redirects=True)

    def _logout(self):
        self.client.get("/logout", follow_redirects=True)

    # ------------------------------------------------------------------

    def test_P3_04_authenticated_resume_analyze(self):
        """P3-04 — Authenticated user can access /resume-analyze."""
        self._login()
        resp = self.client.get("/resume-analyze")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Resume Analyzer", resp.data)
        self._logout()

    def test_P3_05_no_resume_redirects_to_builder(self):
        """P3-05 — /resume-analyze redirects to builder when user has no resume."""
        conn = self._get_conn()
        cur = conn.cursor()
        cur.execute("DELETE FROM users WHERE email='p3norez@veltech.edu.in'")
        conn.commit()
        from werkzeug.security import generate_password_hash
        cur.execute(
            "INSERT INTO users (name, email, password_hash, student_id) VALUES (%s,%s,%s,%s)",
            ("No Resume User", "p3norez@veltech.edu.in",
             generate_password_hash("Test@1234", method="pbkdf2:sha256"), "P3NR001")
        )
        conn.commit()
        nrid = cur.lastrowid
        cur.close()
        conn.close()

        client2 = self.app.test_client(use_cookies=True)
        client2.post("/login",
                     data={"email": "p3norez@veltech.edu.in", "password": "Test@1234"},
                     follow_redirects=True)
        resp = client2.get("/resume-analyze", follow_redirects=False)
        self.assertIn(resp.status_code, (301, 302))
        self.assertIn("resume-builder", resp.headers.get("Location", ""))

        # Cleanup
        conn2 = self._get_conn()
        cur2 = conn2.cursor()
        cur2.execute("DELETE FROM users WHERE id = %s", (nrid,))
        conn2.commit()
        cur2.close()
        conn2.close()

    def test_P3_08_get_all_roles_returns_5(self):
        """P3-08 — get_all_roles() returns exactly 5 job roles."""
        with self.app.app_context():
            from models.job_model import get_all_roles
            roles = get_all_roles()
        self.assertEqual(len(roles), 5,
                         f"Expected 5 roles, got {len(roles)}")

    def test_P3_09_get_role_skills_java_developer(self):
        """P3-09 — get_role_skills() returns correct skills for Java Developer (role_id=1)."""
        with self.app.app_context():
            from models.job_model import get_role_skills
            skills = get_role_skills(1)
        expected = {"Java", "OOP", "Data Structures", "SQL", "MySQL", "Git"}
        self.assertEqual(set(skills), expected,
                         f"Expected {expected}, got {set(skills)}")

    def test_P3_14_skill_gap_valid_role(self):
        """P3-14 — /skill-gap/1 returns 200 for a valid role."""
        self._login()
        resp = self.client.get("/skill-gap/1")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Skill Gap", resp.data)
        self._logout()

    def test_P3_15_recommendations_accessible(self):
        """P3-15 — /recommendations is accessible with a resume."""
        self._login()
        resp = self.client.get("/recommendations")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Job Recommendations", resp.data)
        self._logout()

    def test_P3_16_user_isolation(self):
        """P3-16 — User B sees their own resume skills, not User A's."""
        conn = self._get_conn()
        cur = conn.cursor()
        cur.execute("DELETE FROM resumes WHERE user_id IN (SELECT id FROM users WHERE email='p3userb@veltech.edu.in')")
        cur.execute("DELETE FROM users WHERE email='p3userb@veltech.edu.in'")
        conn.commit()
        from werkzeug.security import generate_password_hash
        cur.execute(
            "INSERT INTO users (name, email, password_hash, student_id) VALUES (%s,%s,%s,%s)",
            ("User B", "p3userb@veltech.edu.in",
             generate_password_hash("Test@1234", method="pbkdf2:sha256"), "P3UB001")
        )
        conn.commit()
        b_id = cur.lastrowid
        cur.execute(
            "INSERT INTO resumes (user_id, resume_title, full_name, email, phone, technical_skills) "
            "VALUES (%s,%s,%s,%s,%s,%s)",
            (b_id, "User B Resume", "User B", "p3userb@veltech.edu.in", "8000000002",
             "Java, C++")
        )
        conn.commit()
        cur.close()
        conn.close()

        client_b = self.app.test_client(use_cookies=True)
        client_b.post("/login",
                      data={"email": "p3userb@veltech.edu.in", "password": "Test@1234"},
                      follow_redirects=True)
        resp = client_b.get("/resume-analyze")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Java", resp.data)
        self.assertNotIn(b"Python", resp.data)

        # Cleanup
        conn2 = self._get_conn()
        cur2 = conn2.cursor()
        cur2.execute("DELETE FROM resumes WHERE user_id = %s", (b_id,))
        cur2.execute("DELETE FROM users WHERE id = %s", (b_id,))
        conn2.commit()
        cur2.close()
        conn2.close()


# ---------------------------------------------------------------------------

if __name__ == "__main__":
    loader = unittest.TestLoader()
    loader.sortTestMethodsUsing = None
    suite = unittest.TestSuite()
    for cls in [
        TestUnauthenticatedAccess,
        TestSkillExtraction,
        TestRecommendationLogic,
        TestAnalyzeRoutes,
    ]:
        suite.addTests(loader.loadTestsFromTestCase(cls))

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)
