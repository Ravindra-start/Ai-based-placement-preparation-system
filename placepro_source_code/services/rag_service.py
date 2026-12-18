"""
services/rag_service.py
------------------------
Phase 6 — RAG (Retrieval-Augmented Generation) Placement Chatbot Service.

Architecture:
  1. KNOWLEDGE BASE — curated documents loaded from knowledge_base/kb_documents.py
  2. CHUNKING      — documents split at paragraph boundaries and stored in DB
  3. RETRIEVAL     — TF-IDF similarity (pure Python stdlib, no external ML libs)
  4. ANSWER GEN    — grounded template generation from retrieved context
                     (LLM hook point provided but not required for operation)

RETRIEVAL METHOD:
  TF-IDF (Term Frequency × Inverse Document Frequency)
  - Term Frequency (TF):  frequency of a term in a chunk.
  - Inverse Document Frequency (IDF): log(N / df) where df = number of chunks
    containing the term. Rare terms get higher weight.
  - Similarity score: cosine similarity between query TF-IDF vector and each
    chunk's TF-IDF vector.
  - Implementation uses only Python's math, re and collections modules.
  - This is fully transparent and explainable.

RELEVANCE THRESHOLD:
  SIMILARITY_THRESHOLD = 0.05
  If the best chunk scores below this, the chatbot declines to answer
  rather than fabricating a response.
  Configurable — increase to be more strict, decrease to be more permissive.

ANSWER GENERATION:
  Currently uses a template-based grounded summariser that:
    - Extracts the most relevant sentences from retrieved chunks.
    - Formats a structured answer with sources.
    - Does NOT invent information beyond what is in the retrieved chunks.
  An LLM hook (generate_with_llm) is provided but left unconnected;
  connect an LLM provider by implementing that function.

HALLUCINATION CONTROL:
  - Answers are built ONLY from retrieved chunk text.
  - If retrieval scores are below threshold, a safe refusal is returned.
  - Sources (document titles) are always shown with successful answers.
  - The service never claims certainty beyond what the knowledge base contains.
"""

import re
import math
import collections

from models.chatbot_model import (
    get_all_chunks,
    upsert_document,
    insert_chunks,
    delete_chunks_for_document,
    document_count,
    chunk_count,
)
from knowledge_base.kb_documents import KNOWLEDGE_DOCUMENTS

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

# Minimum cosine similarity for a chunk to be considered relevant.
# Chunks below this threshold are ignored.
# Range: 0.0 (accept everything) to 1.0 (exact match required).
# Value 0.05 works well for short placement questions against
# paragraph-length chunks.
SIMILARITY_THRESHOLD = 0.05

# Number of top chunks to retrieve and include in the answer context.
TOP_K_CHUNKS = 3

# Maximum number of sentences to include from each retrieved chunk
# when building the answer.
MAX_SENTENCES_PER_CHUNK = 4

# Safe refusal message shown when no relevant context is found.
NO_CONTEXT_RESPONSE = (
    "I could not find enough information about that in the placement knowledge base. "
    "Please ask a question related to placement preparation, aptitude, reasoning, "
    "technical subjects (Java, SQL, Data Structures, OOP), resume or interview preparation."
)


# ---------------------------------------------------------------------------
# Chunking helpers
# ---------------------------------------------------------------------------

def _split_into_chunks(text, min_length=60):
    """
    Split document text into chunks at blank-line paragraph boundaries.

    Args:
        text       : str — full document content
        min_length : int — discard chunks shorter than this (whitespace noise)

    Returns:
        list of str — non-empty paragraph chunks
    """
    paragraphs = re.split(r"\n\s*\n", text.strip())
    chunks = []
    for para in paragraphs:
        cleaned = para.strip()
        if len(cleaned) >= min_length:
            chunks.append(cleaned)
    return chunks


# ---------------------------------------------------------------------------
# TF-IDF Retrieval (pure Python stdlib)
# ---------------------------------------------------------------------------

def _tokenize(text):
    """
    Lowercase and extract word tokens, removing punctuation.
    Returns a list of tokens.
    """
    return re.findall(r"[a-z][a-z']*", text.lower())


def _compute_tf(tokens):
    """
    Term Frequency: fraction of tokens that are the given term.
    Returns dict {term: tf_score}.
    """
    if not tokens:
        return {}
    counter = collections.Counter(tokens)
    total = len(tokens)
    return {term: count / total for term, count in counter.items()}


def _compute_idf(corpus_tokens):
    """
    Inverse Document Frequency over a corpus of token lists.
    idf(t) = log((1 + N) / (1 + df(t))) + 1   (smoothed)

    Args:
        corpus_tokens: list of list of str

    Returns:
        dict {term: idf_score}
    """
    N = len(corpus_tokens)
    df = collections.defaultdict(int)
    for tokens in corpus_tokens:
        for term in set(tokens):
            df[term] += 1
    idf = {}
    for term, count in df.items():
        idf[term] = math.log((1 + N) / (1 + count)) + 1
    return idf


def _cosine_similarity(vec_a, vec_b):
    """
    Cosine similarity between two TF-IDF dicts.
    Returns float in [0, 1].
    """
    common = set(vec_a) & set(vec_b)
    if not common:
        return 0.0
    dot = sum(vec_a[t] * vec_b[t] for t in common)
    mag_a = math.sqrt(sum(v * v for v in vec_a.values()))
    mag_b = math.sqrt(sum(v * v for v in vec_b.values()))
    if mag_a == 0 or mag_b == 0:
        return 0.0
    return dot / (mag_a * mag_b)


def retrieve_relevant_chunks(query, chunks_data=None, top_k=TOP_K_CHUNKS):
    """
    Retrieve the most relevant knowledge-base chunks for a given query.

    Args:
        query       : str — the user's question
        chunks_data : list of dicts (from get_all_chunks()) or None to auto-load
        top_k       : int — maximum number of chunks to return

    Returns:
        list of dicts, sorted by similarity descending:
            [{chunk_text, document_id, title, topic, source, similarity}, ...]
        Empty list if no chunks meet the threshold.
    """
    if chunks_data is None:
        chunks_data = get_all_chunks()

    if not chunks_data:
        return []

    # Build corpus token lists
    corpus_tokens = [_tokenize(c["chunk_text"]) for c in chunks_data]

    # Compute IDF over entire corpus
    idf = _compute_idf(corpus_tokens)

    # Build TF-IDF vectors for each chunk
    chunk_vectors = []
    for tokens in corpus_tokens:
        tf = _compute_tf(tokens)
        tfidf = {term: tf_val * idf.get(term, 1.0) for term, tf_val in tf.items()}
        chunk_vectors.append(tfidf)

    # Build query TF-IDF vector
    query_tokens = _tokenize(query)
    query_tf = _compute_tf(query_tokens)
    query_vector = {
        term: tf_val * idf.get(term, math.log((1 + len(corpus_tokens)) / 1) + 1)
        for term, tf_val in query_tf.items()
    }

    # Score each chunk
    scored = []
    for i, chunk in enumerate(chunks_data):
        sim = _cosine_similarity(query_vector, chunk_vectors[i])
        if sim >= SIMILARITY_THRESHOLD:
            scored.append({
                "chunk_text":  chunk["chunk_text"],
                "document_id": chunk["document_id"],
                "title":       chunk["title"],
                "topic":       chunk["topic"],
                "source":      chunk["source"],
                "similarity":  round(sim, 4),
            })

    # Sort by similarity descending, return top_k
    scored.sort(key=lambda x: x["similarity"], reverse=True)
    return scored[:top_k]


# ---------------------------------------------------------------------------
# Answer generation (template-based, grounded in retrieved context)
# ---------------------------------------------------------------------------

def _extract_key_sentences(text, max_sentences=MAX_SENTENCES_PER_CHUNK):
    """
    Extract up to max_sentences from a chunk text.
    Splits on sentence boundaries and returns leading sentences.
    """
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    # Prefer non-trivially short sentences
    good = [s.strip() for s in sentences if len(s.strip()) > 20]
    return good[:max_sentences]


def _build_grounded_answer(query, retrieved_chunks, target_role=None):
    """
    Build a grounded answer from retrieved chunk content.

    This function:
      - Uses ONLY text from retrieved_chunks.
      - Does NOT invent facts.
      - Structures the answer for a student audience.
      - Optionally mentions the student's target role as context.

    Args:
        query            : str — original question
        retrieved_chunks : list of dicts from retrieve_relevant_chunks()
        target_role      : str | None — student's selected job role

    Returns:
        dict:
            answer  : str — the grounded answer text
            sources : list of str — document titles used
    """
    if not retrieved_chunks:
        return {"answer": NO_CONTEXT_RESPONSE, "sources": []}

    # Collect unique source titles
    seen_titles = []
    for chunk in retrieved_chunks:
        title = chunk["title"]
        if title not in seen_titles:
            seen_titles.append(title)

    # Build answer body from retrieved sentences
    answer_parts = []

    if target_role:
        answer_parts.append(
            f"Based on your target role ({target_role}) and the placement knowledge base:\n"
        )
    else:
        answer_parts.append("Based on the placement knowledge base:\n")

    for chunk in retrieved_chunks:
        sentences = _extract_key_sentences(chunk["chunk_text"])
        if sentences:
            answer_parts.append(" ".join(sentences))

    # Deduplicate and join
    unique_parts = []
    seen_content = set()
    for part in answer_parts:
        normalized = part.strip().lower()[:80]
        if normalized not in seen_content:
            seen_content.add(normalized)
            unique_parts.append(part.strip())

    answer_text = "\n\n".join(unique_parts)

    return {
        "answer":  answer_text,
        "sources": seen_titles,
    }


# ---------------------------------------------------------------------------
# LLM Hook (not connected — requires API key configuration)
# ---------------------------------------------------------------------------

def generate_with_llm(query, context_text, target_role=None):
    """
    LLM-based answer generation hook (not yet configured).

    To activate:
      1. Install an LLM client library (e.g., google-generativeai, openai).
      2. Add the API key to .env (e.g., GEMINI_API_KEY or OPENAI_API_KEY).
      3. Implement this function to call the LLM with the grounded prompt below.

    The grounded prompt structure (do NOT modify the constraints):

        You are a placement preparation assistant.
        Answer the student's question using ONLY the context provided below.
        Do not invent facts not present in the context.
        If the context does not contain enough information, say so clearly.
        Keep the answer concise and suitable for a final-year engineering student.

        Context:
        {context_text}

        Student's question: {query}

        Answer:

    Returns:
        None when not configured (caller falls back to template generation).
    """
    # Intentionally unimplemented — requires LLM provider configuration.
    # Return None so the caller uses template-based generation instead.
    return None


# ---------------------------------------------------------------------------
# Main chatbot entry point
# ---------------------------------------------------------------------------

def ask_chatbot(query, target_role=None):
    """
    Process a student's question through the full RAG pipeline.

    Pipeline:
      1. Load all knowledge-base chunks from DB.
      2. Retrieve top-K relevant chunks using TF-IDF similarity.
      3. If no relevant chunks found (below threshold), return safe refusal.
      4. Attempt LLM generation (returns None if not configured).
      5. Fall back to template-based grounded answer.
      6. Return answer + source document titles.

    Args:
        query       : str — the student's question
        target_role : str | None — student's selected job role (optional context)

    Returns:
        dict:
            answer          : str
            sources         : list[str] — document titles used
            retrieved_count : int       — number of relevant chunks found
            method          : str       — 'llm' | 'template' | 'no_context'
    """
    query = (query or "").strip()
    if not query:
        return {
            "answer":          "Please enter a question.",
            "sources":         [],
            "retrieved_count": 0,
            "method":          "no_context",
        }

    # Step 1 — Load chunks
    chunks_data = get_all_chunks()

    # Step 2 — Retrieve relevant chunks
    retrieved = retrieve_relevant_chunks(query, chunks_data=chunks_data)

    # Step 3 — Threshold check
    if not retrieved:
        return {
            "answer":          NO_CONTEXT_RESPONSE,
            "sources":         [],
            "retrieved_count": 0,
            "method":          "no_context",
        }

    # Step 4 — Attempt LLM generation
    context_text = "\n\n---\n\n".join(c["chunk_text"] for c in retrieved)
    llm_answer = generate_with_llm(query, context_text, target_role=target_role)

    if llm_answer:
        sources = list({c["title"] for c in retrieved})
        return {
            "answer":          llm_answer,
            "sources":         sources,
            "retrieved_count": len(retrieved),
            "method":          "llm",
        }

    # Step 5 — Template-based grounded answer
    result = _build_grounded_answer(query, retrieved, target_role=target_role)

    return {
        "answer":          result["answer"],
        "sources":         result["sources"],
        "retrieved_count": len(retrieved),
        "method":          "template",
    }


# ---------------------------------------------------------------------------
# Knowledge-base seeding (idempotent — safe to run multiple times)
# ---------------------------------------------------------------------------

def seed_knowledge_base():
    """
    Load all documents from knowledge_base/kb_documents.py into the DB.

    This function is idempotent:
      - Uses INSERT ... ON DUPLICATE KEY UPDATE so re-running is safe.
      - Chunks are replaced per document on each run.

    Returns:
        dict: {documents_seeded: int, chunks_seeded: int}
    """
    total_docs   = 0
    total_chunks = 0

    for doc in KNOWLEDGE_DOCUMENTS:
        doc_id = upsert_document(
            title=doc["title"],
            topic=doc["topic"],
            source=doc["source"],
        )
        chunks = _split_into_chunks(doc["content"])
        delete_chunks_for_document(doc_id)
        insert_chunks(doc_id, chunks)
        total_docs   += 1
        total_chunks += len(chunks)

    return {"documents_seeded": total_docs, "chunks_seeded": total_chunks}


def knowledge_base_status():
    """
    Return summary of the current knowledge base state.

    Returns:
        dict: {document_count: int, chunk_count: int, is_seeded: bool}
    """
    docs   = document_count()
    chunks = chunk_count()
    return {
        "document_count": docs,
        "chunk_count":    chunks,
        "is_seeded":      docs > 0 and chunks > 0,
    }
