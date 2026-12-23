# Lecture 22: Document-level access control

Start from the tag `lecture-22-start` (or from your own branch at that point).
When you are done, your code should behave like the tag `lecture-22-end`.

## 1. `securedesk/rag.py`: the permission filter is part of the query

Replace the line `TODO lecture 22: the permission filter is part of the query`. Keep the indentation shown here.

```python
    # --- lecture 22: the permission filter is part of the query ---
    if not settings.vulnerable("RAG_NO_ACL"):
        sql += " AND d.audience IN ('all', ?)"
        params = (user.role,)
    # --- end lecture 22 ---
```

## Check

```
ruff check .
pytest
python -m attacks.scoreboard
```
