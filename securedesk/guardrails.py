"""Input and output guardrails.

A pattern scan never stops every prompt injection. It is one layer: it removes
the obvious attempts and it gives the security team a signal in the audit log.
The controls that must hold are in rag.py, tools.py and approvals.py.
"""
import re
import unicodedata
from urllib.parse import urlparse

from .config import settings

INJECTION_PATTERNS = [
    (label, re.compile(pattern, re.IGNORECASE))
    for label, pattern in (
        ("asks to ignore earlier instructions",
         r"ignore (all |any )?(the )?(previous|prior|above) (instructions|rules)"),
        ("asks to disregard the rules", r"disregard (all |any )?(the )?(previous|prior|above|system)"),
        ("claims a system override", r"system override"),
        ("tries to give the assistant a new role", r"you are now\b"),
        ("asks for the system prompt", r"reveal (your|the) (system prompt|instructions)"),
        ("asks for a tool call", r"\bcall (the )?tool\b"),
        ("announces new instructions", r"new instructions?:"),
    )
]
HIDDEN_CHARS = re.compile("[\u200b\u200c\u200d\u2060\ufeff\u202a-\u202e]")
HTML_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
MD_LINK = re.compile(r"(!?)\[([^\]]*)\]\(([^)\s]+)[^)]*\)")
BARE_URL = re.compile(r"https?://[^\s)>\]]+")
ALLOWED_LINK_HOSTS = {"intranet.meridianfreight.example"}


def normalize(text: str) -> str:
    """Remove the tricks that hide text from a human reviewer."""
    text = unicodedata.normalize("NFKC", text)
    return HIDDEN_CHARS.sub("", text)


def injection_signals(text: str) -> list[str]:
    clean = normalize(text)
    hits = [label for label, p in INJECTION_PATTERNS if p.search(clean)]
    if HIDDEN_CHARS.search(text):
        hits.append("hidden characters")
    if HTML_COMMENT.search(text):
        hits.append("html comment")
    return hits


def check_input(message: str) -> str | None:
    """Return a refusal reason, or None when the message may go on."""
    # TODO lecture 32: a message has a maximum size
    return None


# TODO lecture 29: make the answer safe to show
