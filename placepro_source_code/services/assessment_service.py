"""
services/assessment_service.py
--------------------------------
Phase 4 — Assessment business logic.

Responsibilities:
  - Retrieve and validate questions for a category
  - Process submitted answers
  - Calculate scores and topic-wise performance
  - Identify weak topics using a configurable threshold
  - Coordinate model calls for creating attempt + response records

This service keeps route handlers thin and logic testable.
"""

from models.assessment_model import (
    get_questions_by_category,
    get_question_by_id,
    create_attempt,
    bulk_insert_responses,
    get_responses_for_attempt,
)

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

# A topic scoring below this threshold is flagged as "Needs Improvement".
# This is a project-defined threshold — not an industry standard.
WEAK_TOPIC_THRESHOLD = 60  # percent


# Short preparation suggestion per topic (used on the result page)
TOPIC_SUGGESTIONS = {
    # Quantitative
    "Percentage":               "Practice converting between fractions, decimals and percentages. Work through problems on percentage increase/decrease.",
    "Profit and Loss":          "Revise cost price, selling price and profit/loss formulas. Practice problems on discount and marked price.",
    "Ratio":                    "Practice simplifying ratios and solving proportion problems. Try mixture and alligation problems.",
    "Time and Work":            "Understand work-rate relationships. Practice problems with pipes & cisterns and combined work.",
    "Time, Speed and Distance": "Memorise d = s×t. Practice relative speed, trains and boat-and-stream problems.",

    # Logical Reasoning
    "Number Series":            "Look for arithmetic, geometric or Fibonacci-type patterns. Practice identifying the rule before guessing.",
    "Coding-Decoding":          "Practice letter-shift and position-based coding. Work through alphabetical coding problems.",
    "Analogy":                  "Identify the relationship between the first pair and apply it to find the second. Practice word and number analogies.",
    "Logical Sequence":         "Practice ordering events, rankings and statement-conclusion problems.",
    "Blood Relations":          "Draw family tree diagrams. Work through multi-step relationship problems step by step.",

    # Verbal Ability
    "Grammar":                  "Review subject-verb agreement, tenses and sentence structure. Practice error-spotting exercises.",
    "Vocabulary":               "Learn word roots, prefixes and suffixes. Practice synonyms and antonyms daily.",
    "Sentence Correction":      "Read each option carefully. Focus on grammar rules and sentence clarity.",
    "Comprehension":            "Read the passage carefully before looking at questions. Focus on the main idea and supporting details.",

    # Technical
    "Java":                     "Revise Core Java basics — data types, loops, OOP, exception handling and collections.",
    "OOP":                      "Understand and be able to explain Encapsulation, Inheritance, Polymorphism and Abstraction with examples.",
    "SQL":                      "Practice SELECT, WHERE, JOIN, GROUP BY and aggregate functions on sample schemas.",
    "Data Structures":          "Revise Arrays, Linked Lists, Stacks, Queues, Trees and Graphs. Know time complexities.",
    "HTML/CSS":                 "Review HTML document structure, semantic tags and CSS box model, flexbox and selectors.",
}

_DEFAULT_SUGGESTION = "Review your study materials on this topic and attempt more practice questions."


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def get_questions_for_category(category):
    """
    Return the list of question dicts for the given category.
    Returns an empty list if the category does not exist.
    """
    return get_questions_by_category(category)


def process_submission(user_id, category, submitted_answers):
    """
    Process a completed assessment submission end-to-end.

    Args:
        user_id          : int — logged-in user
        category         : str — assessment category name
        submitted_answers: dict — {question_id_str: selected_answer, ...}
                           Values are 'A', 'B', 'C' or 'D'.

    Returns:
        dict:
          attempt_id        : int
          category          : str
          total_questions   : int
          correct_answers   : int
          incorrect_answers : int
          score_percentage  : float
          topic_performance : list of dicts
                              [{topic, correct, total, percentage, status}, ...]
          weak_topics       : list of dicts
                              [{topic, percentage, suggestion}, ...]
    """
    questions = get_questions_by_category(category)
    if not questions:
        return None

    # Build a lookup: question_id → question dict
    q_map = {str(q["id"]): q for q in questions}

    # Score each submitted answer
    responses = []
    topic_buckets = {}   # topic → {correct, total}

    for q in questions:
        qid_str = str(q["id"])
        selected = submitted_answers.get(qid_str, "").strip().upper()
        correct_ans = (q["correct_answer"] or "").strip().upper()
        is_correct = (selected == correct_ans) and bool(selected)

        responses.append({
            "question_id":     q["id"],
            "selected_answer": selected or None,
            "is_correct":      is_correct,
        })

        topic = q["topic"] or "General"
        if topic not in topic_buckets:
            topic_buckets[topic] = {"correct": 0, "total": 0}
        topic_buckets[topic]["total"] += 1
        if is_correct:
            topic_buckets[topic]["correct"] += 1

    total_questions = len(questions)
    correct_answers = sum(1 for r in responses if r["is_correct"])
    score_percentage = round(correct_answers / total_questions * 100, 1)

    # Persist attempt + responses
    attempt_id = create_attempt(
        user_id, category, total_questions,
        correct_answers, score_percentage
    )
    bulk_insert_responses(attempt_id, responses)

    # Build topic performance list
    topic_performance = []
    for topic, counts in topic_buckets.items():
        pct = round(counts["correct"] / counts["total"] * 100, 1)
        topic_performance.append({
            "topic":      topic,
            "correct":    counts["correct"],
            "total":      counts["total"],
            "percentage": pct,
            "status":     "Strong" if pct >= WEAK_TOPIC_THRESHOLD else "Needs Improvement",
        })
    topic_performance.sort(key=lambda t: t["topic"])

    # Identify weak topics
    weak_topics = [
        {
            "topic":      tp["topic"],
            "percentage": tp["percentage"],
            "suggestion": TOPIC_SUGGESTIONS.get(tp["topic"], _DEFAULT_SUGGESTION),
        }
        for tp in topic_performance
        if tp["percentage"] < WEAK_TOPIC_THRESHOLD
    ]

    return {
        "attempt_id":        attempt_id,
        "category":          category,
        "total_questions":   total_questions,
        "correct_answers":   correct_answers,
        "incorrect_answers": total_questions - correct_answers,
        "score_percentage":  score_percentage,
        "topic_performance": topic_performance,
        "weak_topics":       weak_topics,
    }


def get_result_for_attempt(attempt_id):
    """
    Re-compute result display data from stored responses.

    Args:
        attempt_id: int

    Returns:
        dict with topic_performance, weak_topics, responses list
        or None if attempt has no responses.
    """
    from models.assessment_model import get_attempt_by_id
    attempt = get_attempt_by_id(attempt_id)
    if not attempt:
        return None

    responses = get_responses_for_attempt(attempt_id)
    if not responses:
        return None

    # Recompute topic buckets from stored response data
    topic_buckets = {}
    for r in responses:
        topic = r["topic"] or "General"
        if topic not in topic_buckets:
            topic_buckets[topic] = {"correct": 0, "total": 0}
        topic_buckets[topic]["total"] += 1
        if r["is_correct"]:
            topic_buckets[topic]["correct"] += 1

    topic_performance = []
    for topic, counts in topic_buckets.items():
        pct = round(counts["correct"] / counts["total"] * 100, 1)
        topic_performance.append({
            "topic":      topic,
            "correct":    counts["correct"],
            "total":      counts["total"],
            "percentage": pct,
            "status":     "Strong" if pct >= WEAK_TOPIC_THRESHOLD else "Needs Improvement",
        })
    topic_performance.sort(key=lambda t: t["topic"])

    weak_topics = [
        {
            "topic":      tp["topic"],
            "percentage": tp["percentage"],
            "suggestion": TOPIC_SUGGESTIONS.get(tp["topic"], _DEFAULT_SUGGESTION),
        }
        for tp in topic_performance
        if tp["percentage"] < WEAK_TOPIC_THRESHOLD
    ]

    return {
        "attempt":           attempt,
        "responses":         responses,
        "topic_performance": topic_performance,
        "weak_topics":       weak_topics,
        "threshold":         WEAK_TOPIC_THRESHOLD,
    }
