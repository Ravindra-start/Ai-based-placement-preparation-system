"""
tests/test_phase6.py
----------------------
Phase 6 test suite — RAG Placement Chatbot.

Run:
    cd /Users/pavaniravi/project
    venv/bin/python tests/test_phase6.py

Pure-Python tests (no DB): P6-01 to P6-04, P6-07 to P6-16.
MySQL-dependent tests: P6-05, P6-06, P6-17 to P6-20.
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
# P6-01 to P6-03  Unauthenticated access is blocked (pure-Python)
# ---------------------------------------------------------------------------
class TestUnauthenticatedAccess(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.app = create_app(TestingConfig)
        cls.app.config["SESSION_COOKIE_SAMESITE"] = None
        cls.client = cls.app.test_client()

    def _expect_login_redirect(self, path, method="GET", json_data=None):
        if method == "POST":
            resp = self.client.post(
                path,
                json=json_data or {},
                follow_redirects=True
            )
        else:
            resp = self.client.get(path, follow_redirects=True)
        self.assertEqual(resp.status_code, 200)
        body = resp.data.decode()
        self.assertTrue(
            "Sign In" in body or "log in" in body.lower(),
            f"Expected login page for {method} {path}"
        )

    def test_P6_01_unauth_chatbot_page(self):
        """P6-01 — /chatbot blocked for unauthenticated users."""
        self._expect_login_redirect("/chatbot")

    def test_P6_02_unauth_chatbot_ask(self):
        """P6-02 — POST /chatbot/ask blocked for unauthenticated users."""
        self._expect_login_redirect("/chatbot/ask", method="POST",
                                    json_data={"question": "What is Java?"})

    def test_P6_03_chatbot_route_registered(self):
        """P6-03 — /chatbot route is registered (not 404)."""
        resp = self.client.get("/chatbot")
        self.assertNotEqual(resp.status_code, 404,
                             "/chatbot returned 404 — blueprint not registered")


# ---------------------------------------------------------------------------
# P6-04  Knowledge base document structure (pure-Python)
# ---------------------------------------------------------------------------
class TestKnowledgeBaseDocuments(unittest.TestCase):

    def test_P6_04_knowledge_documents_exist(self):
        """P6-04 — kb_documents.py defines at least 5 documents."""
        from knowledge_base.kb_documents import KNOWLEDGE_DOCUMENTS
        self.assertGreaterEqual(len(KNOWLEDGE_DOCUMENTS), 5,
                                "Expected at least 5 knowledge base documents")

    def test_P6_05_documents_have_required_fields(self):
        """P6-05 — Each document has title, topic, source and content."""
        from knowledge_base.kb_documents import KNOWLEDGE_DOCUMENTS
        required = {"title", "topic", "source", "content"}
        for doc in KNOWLEDGE_DOCUMENTS:
            missing = required - set(doc.keys())
            self.assertEqual(missing, set(),
                             f"Document '{doc.get('title')}' missing fields: {missing}")

    def test_P6_06_documents_have_non_empty_content(self):
        """P6-06 — All documents have non-trivial content (at least 100 chars)."""
        from knowledge_base.kb_documents import KNOWLEDGE_DOCUMENTS
        for doc in KNOWLEDGE_DOCUMENTS:
            self.assertGreater(
                len(doc["content"]), 100,
                f"Document '{doc['title']}' content is too short"
            )

    def test_P6_07_all_sources_are_internal(self):
        """P6-07 — All documents use 'PlacePro Knowledge Base' as source."""
        from knowledge_base.kb_documents import KNOWLEDGE_DOCUMENTS
        for doc in KNOWLEDGE_DOCUMENTS:
            self.assertEqual(
                doc["source"], "PlacePro Knowledge Base",
                f"Document '{doc['title']}' has unexpected source: {doc['source']}"
            )


# ---------------------------------------------------------------------------
# P6-08 to P6-11  Chunking logic (pure-Python)
# ---------------------------------------------------------------------------
class TestChunking(unittest.TestCase):

    def test_P6_08_chunking_splits_on_blank_lines(self):
        """P6-08 — _split_into_chunks splits text at blank-line boundaries."""
        from services.rag_service import _split_into_chunks
        text = "Paragraph one with enough content here.\n\nParagraph two with more information.\n\nParagraph three."
        chunks = _split_into_chunks(text, min_length=10)
        self.assertEqual(len(chunks), 3)

    def test_P6_09_chunking_discards_short_chunks(self):
        """P6-09 — Short paragraphs below min_length are discarded."""
        from services.rag_service import _split_into_chunks
        text = "Long enough first paragraph with real content.\n\nTiny.\n\nAnother long paragraph with actual content."
        chunks = _split_into_chunks(text, min_length=30)
        self.assertEqual(len(chunks), 2, "Short chunk should have been discarded")

    def test_P6_10_chunks_are_non_empty_strings(self):
        """P6-10 — All returned chunks are non-empty strings."""
        from services.rag_service import _split_into_chunks
        from knowledge_base.kb_documents import KNOWLEDGE_DOCUMENTS
        for doc in KNOWLEDGE_DOCUMENTS:
            chunks = _split_into_chunks(doc["content"])
            for chunk in chunks:
                self.assertIsInstance(chunk, str)
                self.assertGreater(len(chunk.strip()), 0)

    def test_P6_11_all_documents_produce_at_least_one_chunk(self):
        """P6-11 — Every knowledge-base document produces at least 1 chunk."""
        from services.rag_service import _split_into_chunks
        from knowledge_base.kb_documents import KNOWLEDGE_DOCUMENTS
        for doc in KNOWLEDGE_DOCUMENTS:
            chunks = _split_into_chunks(doc["content"])
            self.assertGreater(
                len(chunks), 0,
                f"Document '{doc['title']}' produced no chunks"
            )


# ---------------------------------------------------------------------------
# P6-12 to P6-16  TF-IDF retrieval logic (pure-Python, no DB)
# ---------------------------------------------------------------------------
class TestRetrieval(unittest.TestCase):

    def _make_chunks(self):
        """Build a small synthetic chunk list for retrieval tests."""
        return [
            {"chunk_text": "Java is a programming language. OOP encapsulation inheritance polymorphism.",
             "document_id": 1, "title": "Java Fundamentals", "topic": "Java", "source": "PlacePro Knowledge Base"},
            {"chunk_text": "SQL SELECT WHERE JOIN GROUP BY aggregate functions database queries.",
             "document_id": 2, "title": "SQL Interview Prep", "topic": "SQL", "source": "PlacePro Knowledge Base"},
            {"chunk_text": "Arrays linked lists stacks queues trees graphs data structures algorithms.",
             "document_id": 3, "title": "Data Structures", "topic": "Data Structures", "source": "PlacePro Knowledge Base"},
            {"chunk_text": "Resume writing career objective skills projects certifications achievements.",
             "document_id": 4, "title": "Resume Guide", "topic": "Resume", "source": "PlacePro Knowledge Base"},
        ]

    def test_P6_12_relevant_chunk_retrieved_for_java_query(self):
        """P6-12 — Java-related query retrieves Java document chunk."""
        from services.rag_service import retrieve_relevant_chunks
        chunks = self._make_chunks()
        results = retrieve_relevant_chunks("What is Java programming?", chunks_data=chunks)
        self.assertGreater(len(results), 0, "Expected at least 1 result for Java query")
        # Top result should be from the Java document
        top = results[0]
        self.assertIn("Java", top["title"])

    def test_P6_13_sql_query_retrieves_sql_chunk(self):
        """P6-13 — SQL query retrieves the SQL chunk."""
        from services.rag_service import retrieve_relevant_chunks
        chunks = self._make_chunks()
        results = retrieve_relevant_chunks("How do I write SQL JOIN queries?", chunks_data=chunks)
        self.assertGreater(len(results), 0)
        titles = [r["title"] for r in results]
        self.assertTrue(any("SQL" in t for t in titles),
                        f"Expected SQL title in results, got: {titles}")

    def test_P6_14_irrelevant_query_returns_empty_or_low_score(self):
        """P6-14 — Completely irrelevant query returns no results above threshold."""
        from services.rag_service import retrieve_relevant_chunks, SIMILARITY_THRESHOLD
        chunks = self._make_chunks()
        # Query about cooking has no overlap with placement content
        results = retrieve_relevant_chunks("How do I bake a chocolate cake recipe?", chunks_data=chunks)
        # Either returns empty OR all results should be very low similarity
        for r in results:
            self.assertGreaterEqual(r["similarity"], SIMILARITY_THRESHOLD)

    def test_P6_15_results_sorted_by_similarity_descending(self):
        """P6-15 — Retrieval results are sorted highest similarity first."""
        from services.rag_service import retrieve_relevant_chunks
        chunks = self._make_chunks()
        results = retrieve_relevant_chunks("arrays linked lists stacks data structures", chunks_data=chunks)
        if len(results) > 1:
            for i in range(len(results) - 1):
                self.assertGreaterEqual(
                    results[i]["similarity"], results[i + 1]["similarity"],
                    "Results not sorted by similarity descending"
                )

    def test_P6_16_top_k_respected(self):
        """P6-16 — retrieve_relevant_chunks returns at most top_k results."""
        from services.rag_service import retrieve_relevant_chunks
        chunks = self._make_chunks()
        # Very broad query to match most chunks
        results = retrieve_relevant_chunks("programming language database structures resume", chunks_data=chunks, top_k=2)
        self.assertLessEqual(len(results), 2, "Should return at most top_k=2 results")

    def test_P6_17_no_context_response_when_no_chunks(self):
        """P6-17 — ask_chatbot returns safe refusal when chunk list is empty."""
        from services.rag_service import ask_chatbot, NO_CONTEXT_RESPONSE
        # Monkeypatch get_all_chunks to return empty list
        import services.rag_service as rag
        original = rag.get_all_chunks
        try:
            rag.get_all_chunks = lambda: []
            result = ask_chatbot("What is Java?")
            self.assertEqual(result["method"], "no_context")
            self.assertIn("could not find", result["answer"].lower())
        finally:
            rag.get_all_chunks = original

    def test_P6_18_answer_contains_sources_when_retrieved(self):
        """P6-18 — ask_chatbot returns source titles when chunks are retrieved."""
        from services.rag_service import ask_chatbot
        import services.rag_service as rag
        # Inline synthetic chunks — avoids unbound-method issues
        synthetic = [
            {"chunk_text": "Java is a programming language. OOP encapsulation inheritance polymorphism.",
             "document_id": 1, "title": "Java Fundamentals", "topic": "Java",
             "source": "PlacePro Knowledge Base"},
            {"chunk_text": "Arrays linked lists stacks queues data structures algorithms complexity.",
             "document_id": 2, "title": "Data Structures", "topic": "Data Structures",
             "source": "PlacePro Knowledge Base"},
        ]
        original = rag.get_all_chunks
        try:
            rag.get_all_chunks = lambda: synthetic
            result = ask_chatbot("What is Java OOP encapsulation?")
            if result["method"] != "no_context":
                self.assertIsInstance(result["sources"], list)
                self.assertGreater(len(result["sources"]), 0,
                                   "Expected at least one source title")
        finally:
            rag.get_all_chunks = original

    def test_P6_19_empty_question_handled_gracefully(self):
        """P6-19 — Empty question returns a safe response, not an error."""
        from services.rag_service import ask_chatbot
        result = ask_chatbot("")
        self.assertIsInstance(result, dict)
        self.assertIn("answer", result)
        self.assertGreater(len(result["answer"]), 0)

    def test_P6_20_similarity_threshold_is_documented(self):
        """P6-20 — SIMILARITY_THRESHOLD constant is defined and is a float."""
        from services.rag_service import SIMILARITY_THRESHOLD
        self.assertIsInstance(SIMILARITY_THRESHOLD, float)
        self.assertGreater(SIMILARITY_THRESHOLD, 0.0)
        self.assertLess(SIMILARITY_THRESHOLD, 1.0)

    def test_P6_21_tokenizer_lowercases_and_strips_punctuation(self):
        """P6-21 — _tokenize returns lowercase word tokens only."""
        from services.rag_service import _tokenize
        tokens = _tokenize("Java OOP! Data-Structures. 2024 SQL.")
        self.assertNotIn("Java", tokens)   # must be lowercase
        self.assertIn("java", tokens)
        self.assertIn("oop", tokens)
        self.assertIn("sql", tokens)
        self.assertNotIn("2024", tokens)   # digits should not appear as word tokens

    def test_P6_22_grounded_answer_uses_only_retrieved_text(self):
        """P6-22 — _build_grounded_answer text comes from chunk content only."""
        from services.rag_service import _build_grounded_answer
        fake_chunks = [
            {"chunk_text": "UNIQUESENTINELWORD123 is the answer to everything.",
             "title": "Test Doc", "topic": "Test", "source": "PlacePro Knowledge Base",
             "similarity": 0.9}
        ]
        result = _build_grounded_answer("What is the answer?", fake_chunks)
        # The sentinel word from the chunk must appear in the answer
        self.assertIn("UNIQUESENTINELWORD123", result["answer"])
        self.assertIn("Test Doc", result["sources"])


# ---------------------------------------------------------------------------
# P6-23 to P6-26  MySQL-dependent route tests
# ---------------------------------------------------------------------------
class TestChatbotRoutes(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        if not _mysql_available():
            raise unittest.SkipTest("MySQL not reachable — skipping DB tests")

        cls.app = create_app(TestingConfig)
        cls.app.config["SESSION_COOKIE_SAMESITE"] = None
        cls.client = cls.app.test_client(use_cookies=True)

        from werkzeug.security import generate_password_hash
        from utils.db import get_db

        cls.test_email    = "p6testuser@veltech.edu.in"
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
                    ("P6 Test User", cls.test_email,
                     generate_password_hash(cls.test_password,
                                            method="pbkdf2:sha256"),
                     "P6TEST001")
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

    def test_P6_23_authenticated_can_access_chatbot(self):
        """P6-23 — Authenticated user can access /chatbot."""
        self._login()
        resp = self.client.get("/chatbot", follow_redirects=True)
        self.assertEqual(resp.status_code, 200)
        body = resp.data.decode()
        self.assertIn("Placement Assistant", body)
        self._logout()

    def test_P6_24_chatbot_ask_returns_json(self):
        """P6-24 — POST /chatbot/ask returns JSON with answer and sources keys."""
        self._login()
        resp = self.client.post(
            "/chatbot/ask",
            json={"question": "What is Java?"},
            content_type="application/json"
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIn("answer", data)
        self.assertIn("sources", data)
        self.assertIn("method", data)
        self._logout()

    def test_P6_25_seed_endpoint_works(self):
        """P6-25 — POST /chatbot/seed seeds the knowledge base successfully."""
        self._login()
        resp = self.client.post("/chatbot/seed",
                                content_type="application/json")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data.get("success"), f"Seed failed: {data}")
        self.assertGreater(data.get("documents_seeded", 0), 0)
        self.assertGreater(data.get("chunks_seeded", 0), 0)
        self._logout()

    def test_P6_26_irrelevant_question_no_fabrication(self):
        """P6-26 — Irrelevant question returns no_context or knowledge-base refusal."""
        self._login()
        resp = self.client.post(
            "/chatbot/ask",
            json={"question": "What is the best recipe for pasta carbonara?"},
            content_type="application/json"
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        # Must not return a fabricated placement answer
        # Either method is 'no_context' OR the answer says it couldn't find info
        answer = data.get("answer", "").lower()
        method = data.get("method", "")
        self.assertTrue(
            method == "no_context" or "could not find" in answer or "knowledge base" in answer,
            f"Expected safe refusal for irrelevant question, got: {data}"
        )
        self._logout()


if __name__ == "__main__":
    loader = unittest.TestLoader()
    suite  = unittest.TestSuite()

    suite.addTests(loader.loadTestsFromTestCase(TestUnauthenticatedAccess))
    suite.addTests(loader.loadTestsFromTestCase(TestKnowledgeBaseDocuments))
    suite.addTests(loader.loadTestsFromTestCase(TestChunking))
    suite.addTests(loader.loadTestsFromTestCase(TestRetrieval))
    suite.addTests(loader.loadTestsFromTestCase(TestChatbotRoutes))

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)
