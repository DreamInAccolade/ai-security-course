"""Look for secrets in the files tracked by git.

    python tools/secretscan.py

Exit code 1 when something is found, so a pipeline can stop a commit.
A line that ends with the comment `secretscan: allow` is skipped. Use it
only for values that are public on purpose, and say why on the same line.
"""
# TODO lecture 15: a small secret scanner
