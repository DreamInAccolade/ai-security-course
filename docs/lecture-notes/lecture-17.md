# Lecture 17: Conversations belong to their owner

Start from the tag `lecture-17-start` (or from your own branch at that point).
When you are done, your code should behave like the tag `lecture-17-end`.

## 1. `securedesk/agent.py`: a chat can only continue the user's own conversation

Replace the line `TODO lecture 17: a chat can only continue the user's own conversation`. Keep the indentation shown here.

```python
        # --- lecture 17: a chat can only continue the user's own conversation ---
        if row["owner"] != user.username and not settings.vulnerable("CROSS_USER"):
            raise HTTPException(404, "Conversation not found")
        # --- end lecture 17 ---
```

## 2. `securedesk/api.py`: only the owner may read a conversation

Replace the line `TODO lecture 17: only the owner may read a conversation`. Keep the indentation shown here.

```python
        # --- lecture 17: only the owner may read a conversation ---
        if row["owner"] != user.username and not settings.vulnerable("CROSS_USER"):
            # Same answer for "missing" and "not yours": no hint that it exists.
            raise HTTPException(404, "Conversation not found")
        # --- end lecture 17 ---
```

## Check

```
ruff check .
pytest
python -m attacks.scoreboard
```
