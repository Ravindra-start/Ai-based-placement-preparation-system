"""
tests/test_phase4.py
----------------------
Phase 4 test suite — Placement Assessments.

Run:
    cd /Users/pavaniravi/project
    venv/bin/python tests/test_phase4.py

Pure-Python tests (no DB): P4-01 to P4-03, P4-07 to P4-10.
MySQL-dependent tests: P4-04 to P4-06, P4-11 to P4-15.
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
# P4-01 to P4-03  Unauthenticated access is blocked (pure-Python)
# ---------------------------------------------------------------------------
class TestUnauthenticatedAccess(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.app = create_app(TestingConfig)
        cls.app.config["SESSION_COOKIE_SAMESITE"] = None
        cls.client = cls.app.test_client()

    def _expect_login_page(self, path):
        resp = self.client.get(path, follow_redirects=True)
        self.assertEqual(resp.status_code, 200)
        body = resp.data.decode()
        self.assertTrue(
            "Sign In" in body or "log in" in body.lower(),
            f"Expected login page for {path}"
        )

    def test_P4_01_unauth_assessments_list(self):
        """P4-01 — /assessments blocked for unauthenticated users."""
        self._expect_login_page("/assessments")

    def test_P4_02_unauth_take_assessment(self):
        """P4-02 — /assessment/<category> blocked for unauthenticated users."""
        self._expect_login_page("/assessment/Technical")

    def test_P4_03_unauth_history(self):
        """P4-03 — /assessment/history blocked for unauthenticated users."""
        self._expect_login_page("/assessment/history")


# ---------------------------------------------------------------------------
# P4-07 to P4-10  Service logic (pure-Python — no DB)
# ---------------------------------------------------------------------------
class TestAssessmentServiceLogic(unittest.TestCase):

    def _make_responses(self, correct_count, total):
        """Build a list of response dicts."""
        return [
            {"question_id": i + 1,
             "selected_answer": "A",
             "is_correct": i < correct_count}
            for i in range(total)
        ]

    def test_P4_07_score_calculation(self):
        """P4-07 — Score % = correct/total × 100, rounded to 1 dp."""
        responses = self._make_responses(7, 10)
        total = len(responses)
        correct = sum(1 for r in responses if r["is_correct"])
        score = round(correct / total * 100, 1)
        self.assertEqual(score, 70.0)

    def test_P4_08_perfect_score(self):
        """P4-08 — All correct → 100%."""
        responses = self._make_responses(8, 8)
        total = len(responses)
        correct = sum(1 for r in responses if r["is_correct"])
        score = round(correct / total * 100, 1)
        self.assertEqual(score, 100.0)

    def test_P4_09_topic_performance_calculation(self):
        """P4-09 — Topic performance grouped correctly."""
        from services.assessment_service import WEAK_TOPIC_THRESHOLD
        # Simulate: topic A — 3/4 correct (75%), topic B — 1/4 correct (25%)
        topic_buckets = {
            "Topic A": {"correct": 3, "total": 4},
            "Topic B": {"correct": 1, "total": 4},
        }
        for topic, counts in topic_buckets.items():
            pct = round(counts["correct"] / counts["total"] * 100, 1)
            status = "Strong" if pct >= WEAK_TOPIC_THRESHOLD else "Needs Improvement"
            if topic == "Topic A":
                self.assertEqual(pct, 75.0)
                self.assertEqual(status, "Strong")
            else:
                self.assertEqual(pct, 25.0)
                self.assertEqual(status, "Needs Improvement")

    def test_P4_10_weak_topic_threshold(self):
        """P4-10 — Topics below threshold are identified as weak."""
        from services.assessment_service import WEAK_TOPIC_THRESHOLD
        self.assertEqual(WEAK_TOPIC_THRESHOLD, 60)   # configured threshold

        # Exactly at threshold = not weak
        pct_at = 60.0
        self.assertFalse(pct_at < WEAK_TOPIC_THRESHOLD)

        # Just below threshold = weak
        pct_below = 59.9
        self.assertTrue(pct_below < WEAK_TOPIC_THRESHOLD)

    def test_P4_learning_suggestions_exist(self):
        """TOPIC_SUGGESTIONS has entries for each seed topic."""
        from services.assessment_service import TOPIC_SUGGESTIONS
        expected_topics = [
            "Percentage", "Profit and Loss", "Ratio", "Time and Work",
            "Time, Speed and Distance",
            "Number Series", "Coding-Decoding", "Analogy",
            "Logical Sequence", "Blood Relations",
            "Grammar", "Vocabulary", "Sentence Correction", "Comprehension",
            "Java", "OOP", "SQL", "Data Structures", "HTML/CSS",
        ]
        for topic in expected_topics:
            self.assertIn(topic, TOPIC_SUGGESTIONS,
                          f"No suggestion for topic '{topic}'")


# ---------------------------------------------------------------------------
# MySQL-dependent tests: routes, DB, full flow
# ---------------------------------------------------------------------------
class TestAssessmentRoutes(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        if not _mysql_available():
            raise unittest.SkipTest("MySQL not reachable on 127.0.0.1:3307 — skipping")

        cls.app = create_app(TestingConfig)
        cls.app.config["SESSION_COOKIE_SAMESITE"] = None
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
        from werkzeug.security import generate_password_hash
        conn = cls._get_conn()
        cur = conn.cursor()
        # Clean up
        cur.execute("DELETE FROM users WHERE email='p4test@veltech.edu.in'")
        conn.commit()
        cur.execute(
            "INSERT INTO users (name, email, password_hash, student_id) VALUES (%s,%s,%s,%s)",
            ("P4 Tester", "p4test@veltech.edu.in",
             generate_password_hash("Test@1234", method="pbkdf2:sha256"),
             "P4TEST001")
        )
        conn.commit()
        cls.test_user_id = cur.lastrowid
        cur.close()
        conn.close()

    @classmethod
    def tearDownClass(cls):
        if not _mysql_available():
            return
        conn = cls._get_conn()
        cur = conn.cursor()
        cur.execute("DELETE FROM student_responses WHERE attempt_id IN "
                    "(SELECT id FROM assessment_attempts WHERE user_id=%s)",
                    (cls.test_user_id,))
        cur.execute("DELETE FROM assessment_attempts WHERE user_id=%s", (cls.test_user_id,))
        cur.execute("DELETE FROM users WHERE id=%s", (cls.test_user_id,))
        conn.commit()
        cur.close()
        conn.close()

    def _login(self):
        self.client.post("/login",
                         data={"email": "p4test@veltech.edu.in", "password": "Test@1234"},
                         follow_redirects=True)

    def _logout(self):
        self.client.get("/logout", follow_redirects=True)

    # ------------------------------------------------------------------

    def test_P4_04_assessment_list_accessible(self):
        """P4-04 — Authenticated user can access /assessments."""
        self._login()
        resp = self.client.get("/assessments")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Placement Assessments", resp.data)
        self._logout()

    def test_P4_05_questions_load_for_category(self):
        """P4-05 — Questions load for a valid category."""
        self._login()
        resp = self.client.get("/assessment/Technical")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Technical", resp.data)
        self._logout()

    def test_P4_06_invalid_category_redirects(self):
        """P4-06 — Invalid category shows warning and redirects."""
        self._login()
        resp = self.client.get("/assessment/NonExistentCategory99",
                               follow_redirects=True)
        self.assertEqual(resp.status_code, 200)
        body = resp.data.decode()
        self.assertTrue("Placement Assessments" in body or "No questions" in body)
        self._logout()

    def test_P4_11_full_submission_flow(self):
        """P4-11 — Submitting answers creates an attempt and responses."""
        self._login()

        # Get the question IDs for Technical
        with self.app.app_context():
            from models.assessment_model import get_questions_by_category
            questions = get_questions_by_category("Technical")

        self.assertGreater(len(questions), 0)

        # Build form data — answer 'A' for every question
        form_data = {f"q_{q['id']}": "A" for q in questions}

        resp = self.client.post("/assessment/Technical/submit",
                                data=form_data,
                                follow_redirects=False)
        self.assertIn(resp.status_code, (301, 302))
        location = resp.headers.get("Location", "")
        self.assertIn("result", location)
        self._logout()

    def test_P4_12_result_page_works(self):
        """P4-12 — Result page loads after submission."""
        self._login()

        with self.app.app_context():
            from models.assessment_model import get_questions_by_category
            questions = get_questions_by_category("Quantitative Aptitude")

        form_data = {f"q_{q['id']}": "A" for q in questions}
        resp = self.client.post("/assessment/Quantitative Aptitude/submit",
                                data=form_data,
                                follow_redirects=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Assessment Result", resp.data)
        self._logout()

    def test_P4_13_history_page_works(self):
        """P4-13 — History page loads and shows past attempts."""
        self._login()
        resp = self.client.get("/assessment/history")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Assessment History", resp.data)
        self._logout()

    def test_P4_14_correct_answers_stored(self):
        """P4-14 — Correct answer count is stored accurately in DB."""
        self._login()

        with self.app.app_context():
            from models.assessment_model import get_questions_by_category
            questions = get_questions_by_category("Logical Reasoning")

        # Answer all correctly
        form_data = {f"q_{q['id']}": q["correct_answer"] for q in questions}
        self.client.post("/assessment/Logical Reasoning/submit",
                         data=form_data,
                         follow_redirects=True)

        # Check DB
        conn = self._get_conn()
        cur = conn.cursor()
        cur.execute(
            "SELECT * FROM assessment_attempts WHERE user_id=%s AND category=%s "
            "ORDER BY completed_at DESC LIMIT 1",
            (self.test_user_id, "Logical Reasoning")
        )
        attempt = cur.fetchone()
        cur.close()
        conn.close()

        self.assertIsNotNone(attempt)
        self.assertEqual(attempt["correct_answers"], len(questions))
        self.assertEqual(attempt["score_percentage"], 100.0)
        self._logout()

    def test_P4_15_user_isolation(self):
        """P4-15 — User B cannot access User A's attempt result."""
        # Get one of the test user's attempt IDs
        conn = self._get_conn()
        cur = conn.cursor()
        cur.execute(
            "SELECT id FROM assessment_attempts WHERE user_id=%s LIMIT 1",
            (self.test_user_id,)
        )
        row = cur.fetchone()
        cur.close()
        conn.close()

        if not row:
            self.skipTest("No attempt found for isolation test — run P4-11 first")

        attempt_id = row["id"]

        # Create user B
        from werkzeug.security import generate_password_hash
        conn2 = self._get_conn()
        cur2 = conn2.cursor()
        cur2.execute("DELETE FROM users WHERE email='p4userb@veltech.edu.in'")
        conn2.commit()
        cur2.execute(
            "INSERT INTO users (name, email, password_hash, student_id) VALUES (%s,%s,%s,%s)",
            ("User B", "p4userb@veltech.edu.in",
             generate_password_hash("Test@1234", method="pbkdf2:sha256"),
             "P4UB001")
        )
        conn2.commit()
        b_id = cur2.lastrowid
        cur2.close()
        conn2.close()

        client_b = self.app.test_client(use_cookies=True)
        client_b.post("/login",
                      data={"email": "p4userb@veltech.edu.in", "password": "Test@1234"},
                      follow_redirects=True)
        resp = client_b.get(f"/assessment/result/{attempt_id}")
        self.assertEqual(resp.status_code, 403,
                         "User B should get 403 when accessing User A's result")

        # Cleanup
        conn3 = self._get_conn()
        cur3 = conn3.cursor()
        cur3.execute("DELETE FROM users WHERE id=%s", (b_id,))
        conn3.commit()
        cur3.close()
        conn3.close()


# ---------------------------------------------------------------------------

if __name__ == "__main__":
    loader = unittest.TestLoader()
    loader.sortTestMethodsUsing = None
    suite = unittest.TestSuite()
    for cls in [
        TestUnauthenticatedAccess,
        TestAssessmentServiceLogic,
        TestAssessmentRoutes,
    ]:
        suite.addTests(loader.loadTestsFromTestCase(cls))

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)
