"""
routes/chatbot_routes.py
-------------------------
Phase 6 — RAG Placement Chatbot routes.

Endpoints:
  GET  /chatbot        — chatbot UI page
  POST /chatbot/ask    — submit question, return JSON response
  POST /chatbot/seed   — (re-)seed the knowledge base (admin convenience)

Blueprint: chatbot
"""

from flask import Blueprint, render_template, request, jsonify, session

from utils.auth import login_required, get_current_user_id
from services.rag_service import ask_chatbot, seed_knowledge_base, knowledge_base_status
from models.preparation_model import get_target_role

chatbot_bp = Blueprint("chatbot", __name__)

# Maximum number of conversation turns kept in session (memory management)
_MAX_HISTORY = 20


# ---------------------------------------------------------------------------
# GET /chatbot — main chatbot page
# ---------------------------------------------------------------------------

@chatbot_bp.route("/chatbot")
@login_required
def chatbot():
    """
    Display the chatbot UI.
    Passes knowledge-base status and the student's target role (if set)
    so the template can show appropriate context.
    """
    user_id = get_current_user_id()

    # Check KB status (shows warning if not seeded)
    kb_status = knowledge_base_status()

    # Auto-seed if empty (first visit after deploy)
    if not kb_status["is_seeded"]:
        try:
            seed_knowledge_base()
            kb_status = knowledge_base_status()
        except Exception:
            pass  # DB may not be available in test env — handled gracefully

    # Get student's target role for personalisation context
    target = get_target_role(user_id)
    target_role_name = target["role_name"] if target else None

    # Retrieve existing session history (if any)
    history = session.get("chat_history", [])

    return render_template(
        "chatbot.html",
        kb_status=kb_status,
        target_role=target_role_name,
        history=history,
    )


# ---------------------------------------------------------------------------
# POST /chatbot/ask — process a question
# ---------------------------------------------------------------------------

@chatbot_bp.route("/chatbot/ask", methods=["POST"])
@login_required
def chatbot_ask():
    """
    Accept a student question via JSON POST, run RAG pipeline, return JSON.

    Request body: {"question": "..."}

    Response:
    {
      "answer":          str,
      "sources":         [str, ...],
      "retrieved_count": int,
      "method":          str,
      "question":        str
    }
    """
    user_id = get_current_user_id()
    data     = request.get_json(silent=True) or {}
    question = (data.get("question") or "").strip()

    if not question:
        return jsonify({"error": "No question provided."}), 400

    # Personalisation: include target role if the student has selected one
    target = get_target_role(user_id)
    target_role = target["role_name"] if target else None

    # Run RAG pipeline
    result = ask_chatbot(question, target_role=target_role)

    # Persist to session history (capped at MAX_HISTORY turns)
    history = session.get("chat_history", [])
    history.append({
        "question": question,
        "answer":   result["answer"],
        "sources":  result["sources"],
        "method":   result["method"],
    })
    if len(history) > _MAX_HISTORY:
        history = history[-_MAX_HISTORY:]
    session["chat_history"] = history
    session.modified = True

    return jsonify({
        "question":        question,
        "answer":          result["answer"],
        "sources":         result["sources"],
        "retrieved_count": result["retrieved_count"],
        "method":          result["method"],
    })


# ---------------------------------------------------------------------------
# POST /chatbot/seed — (re-)seed knowledge base
# ---------------------------------------------------------------------------

@chatbot_bp.route("/chatbot/seed", methods=["POST"])
@login_required
def chatbot_seed():
    """
    Re-seed the knowledge base from the built-in document set.
    Returns JSON with seeding result.
    This endpoint is protected by login_required (students only).
    In a real deployment this would be an admin-only action.
    """
    try:
        result = seed_knowledge_base()
        return jsonify({"success": True, **result})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# ---------------------------------------------------------------------------
# GET /chatbot/clear — clear conversation history
# ---------------------------------------------------------------------------

@chatbot_bp.route("/chatbot/clear", methods=["POST"])
@login_required
def chatbot_clear():
    """Clear the session conversation history."""
    session.pop("chat_history", None)
    return jsonify({"success": True})
