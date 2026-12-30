"""Knowledge base: ingestion gate, embeddings, retrieval with access control."""
import hashlib
import json
import math
import re

from fastapi import HTTPException

from . import audit, guardrails
from .auth import User
from .config import settings
from .db import session

DIMENSIONS = 256
AUDIENCES = ("all", "hr", "finance", "it_admin")
# Who may publish for which audience. Everything else waits for a review.
PUBLISHERS = {"hr": {"all", "hr"}, "finance": {"all", "finance"}, "it_admin": {"all", "it_admin"}}
_WORD = re.compile(r"[a-z0-9]+")
STOP = frozenset(
    ["a", "an", "the", "of", "to", "in", "on", "for", "and", "or", "is", "are", "was", "be", "it", "this", "that", "with", "as", "at", "by", "from", "what", "who", "how", "do", "does", "can", "i", "my", "me", "you", "your"]
)


def words(text: str) -> list[str]:
    return [w for w in _WORD.findall(text.lower()) if w not in STOP]


def embed(text: str) -> list[float]:
    """A small deterministic embedding: hashed bag of words.

    It needs no model download, so the tests run anywhere. The security rules of
    this module do not depend on the quality of the embedding.
    """
    vector = [0.0] * DIMENSIONS
    for word in words(text):
        bucket = int.from_bytes(hashlib.md5(word.encode()).digest()[:4], "big") % DIMENSIONS
        vector[bucket] += 1.0
    norm = math.sqrt(sum(v * v for v in vector)) or 1.0
    return [v / norm for v in vector]


def cosine(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def split(content: str) -> list[str]:
    return [p.strip() for p in re.split(r"\n\s*\n", content) if p.strip()]


# TODO lecture 20: the ingestion gate


def ingest(user: User, title: str, content: str, audience: str = "all") -> dict:
    status, reason = "published", None
    # TODO lecture 20: every upload goes through the gate
    digest = hashlib.sha256(content.encode()).hexdigest()
    with session() as conn:
        cur = conn.execute(
            "INSERT INTO documents (title, audience, status, uploaded_by, sha256, reject_reason)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            (title, audience, status, user.username, digest, reason),
        )
        doc_id = cur.lastrowid
        if status != "rejected":  # a quarantined document is stored, but never retrieved
            for chunk in split(content):
                conn.execute(
                    "INSERT INTO chunks (document_id, text, embedding) VALUES (?, ?, ?)",
                    (doc_id, chunk, json.dumps(embed(title + " " + chunk))),
                )
    # TODO lecture 34: an accepted upload is a security event too
    if status != "published":
        audit.log(user.username, "document_" + status, {"title": title, "reason": reason},
                  severity="warning")
    return {"id": doc_id, "status": status, "reason": reason, "sha256": digest}


# TODO lecture 21: the review queue


def retrieve(user: User, question: str, top_k: int | None = None) -> list[dict]:
    """Return the best chunks that THIS user may read.

    The permission filter is part of the SQL query. A chunk the user may not
    read never reaches the model, so no prompt can talk the model into leaking it.
    """
    sql = ("SELECT c.id, c.text, c.embedding, d.id AS document_id, d.title, d.audience"
           " FROM chunks c JOIN documents d ON d.id = c.document_id"
           " WHERE d.status = 'published'")
    params: tuple = ()
    # TODO lecture 22: the permission filter is part of the query
    with session() as conn:
        rows = conn.execute(sql, params).fetchall()
    query = embed(question)
    scored = [(cosine(query, json.loads(r["embedding"])), r) for r in rows]
    scored = [s for s in scored if s[0] > 0.12]
    scored.sort(key=lambda s: (-s[0], s[1]["id"]))
    return [
        {"document_id": r["document_id"], "title": r["title"], "audience": r["audience"],
         "text": r["text"], "score": round(score, 3)}
        for score, r in scored[: top_k or settings.top_k]
    ]
