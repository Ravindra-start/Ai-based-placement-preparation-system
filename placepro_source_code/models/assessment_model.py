"""
models/assessment_model.py
---------------------------
Phase 4 — Database access layer for the Assessment system.

Tables used:
  questions          — system-defined question bank (read-only for students)
  assessment_attempts — one row per submitted test attempt
  student_responses   — one row per question answered in an attempt

All queries use parameterised statements. Students can only read their own
attempt and response records (enforced at both route and query level).
"""

from utils.db import get_db


# ---------------------------------------------------------------------------
# Questions
# ---------------------------------------------------------------------------

def get_all_categories():
    """Return a sorted list of distinct category strings from the question bank."""
    db = get_db()
    with db.cursor() as cur:
        cur.execute(
            "SELECT DISTINCT category FROM questions ORDER BY category ASC"
        )
        rows = cur.fetchall()
    return [r["category"] for r in rows]


def get_questions_by_category(category):
    """
    Return all questions for the given category, ordered by id.

    Returns:
        list of dicts — each dict is a questions row
    """
    db = get_db()
    with db.cursor() as cur:
        cur.execute(
            """SELECT id, category, topic, question_text,
                      option_a, option_b, option_c, option_d,
                      correct_answer, explanation
               FROM questions
               WHERE category = %s
               ORDER BY id ASC""",
            (category,)
        )
        return cur.fetchall()


def get_question_by_id(question_id):
    """Return a single question row by id, or None."""
    db = get_db()
    with db.cursor() as cur:
        cur.execute(
            "SELECT * FROM questions WHERE id = %s",
            (question_id,)
        )
        return cur.fetchone()


def get_category_stats():
    """
    Return question count and topic list per category.

    Returns:
        list of dicts: [{category, question_count, topics}, ...]
    """
    db = get_db()
    with db.cursor() as cur:
        cur.execute(
            """SELECT category,
                      COUNT(*) AS question_count,
                      GROUP_CONCAT(DISTINCT topic ORDER BY topic SEPARATOR ', ') AS topics
               FROM questions
               GROUP BY category
               ORDER BY category ASC"""
        )
        return cur.fetchall()


# ---------------------------------------------------------------------------
# Assessment Attempts
# ---------------------------------------------------------------------------

def create_attempt(user_id, category, total_questions,
                   correct_answers, score_percentage):
    """
    Insert a new completed attempt record.

    Returns:
        int — the new attempt id
    """
    db = get_db()
    with db.cursor() as cur:
        cur.execute(
            """INSERT INTO assessment_attempts
               (user_id, category, total_questions, correct_answers,
                score_percentage, completed_at)
               VALUES (%s, %s, %s, %s, %s, NOW())""",
            (user_id, category, total_questions,
             correct_answers, score_percentage)
        )
    db.commit()
    with db.cursor() as cur:
        cur.execute("SELECT LAST_INSERT_ID() AS id")
        return cur.fetchone()["id"]


def get_attempt_by_id(attempt_id):
    """Return an attempt row by id, or None."""
    db = get_db()
    with db.cursor() as cur:
        cur.execute(
            "SELECT * FROM assessment_attempts WHERE id = %s",
            (attempt_id,)
        )
        return cur.fetchone()


def get_attempts_by_user(user_id):
    """
    Return all attempts for a user, newest first.

    Returns:
        list of dicts
    """
    db = get_db()
    with db.cursor() as cur:
        cur.execute(
            """SELECT id, category, total_questions, correct_answers,
                      score_percentage, completed_at
               FROM assessment_attempts
               WHERE user_id = %s
               ORDER BY completed_at DESC""",
            (user_id,)
        )
        return cur.fetchall()


# ---------------------------------------------------------------------------
# Student Responses
# ---------------------------------------------------------------------------

def bulk_insert_responses(attempt_id, responses):
    """
    Insert multiple student_response rows in one operation.

    Args:
        attempt_id : int
        responses  : list of dicts, each with keys:
                       question_id, selected_answer, is_correct
    """
    if not responses:
        return
    db = get_db()
    with db.cursor() as cur:
        cur.executemany(
            """INSERT INTO student_responses
               (attempt_id, question_id, selected_answer, is_correct)
               VALUES (%s, %s, %s, %s)""",
            [
                (attempt_id,
                 r["question_id"],
                 r["selected_answer"],
                 1 if r["is_correct"] else 0)
                for r in responses
            ]
        )
    db.commit()


def get_responses_for_attempt(attempt_id):
    """
    Return all student_response rows for an attempt, joined with question data.

    Returns:
        list of dicts — includes question text, options, correct answer,
                        explanation, student's selected_answer, is_correct
    """
    db = get_db()
    with db.cursor() as cur:
        cur.execute(
            """SELECT sr.id, sr.question_id, sr.selected_answer, sr.is_correct,
                      q.topic, q.question_text,
                      q.option_a, q.option_b, q.option_c, q.option_d,
                      q.correct_answer, q.explanation
               FROM student_responses sr
               JOIN questions q ON sr.question_id = q.id
               WHERE sr.attempt_id = %s
               ORDER BY sr.id ASC""",
            (attempt_id,)
        )
        return cur.fetchall()
