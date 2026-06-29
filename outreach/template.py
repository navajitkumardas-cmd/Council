"""Tiny `{{placeholder}}` renderer for email templates."""
from __future__ import annotations

import re
from pathlib import Path

PLACEHOLDER_RE = re.compile(r"\{\{\s*(\w+)\s*\}\}")


def render(text: str, ctx: dict) -> str:
    def sub(match: re.Match) -> str:
        key = match.group(1)
        if key not in ctx or ctx[key] is None or ctx[key] == "":
            raise KeyError(f"Template placeholder {{{{{key}}}}} has no value")
        return str(ctx[key])

    return PLACEHOLDER_RE.sub(sub, text)


def load_template(path: Path) -> tuple[str, str]:
    """Templates are markdown with a 'Subject: ...' first line.

    Returns (subject_template, body_template).
    """
    raw = path.read_text()
    lines = raw.splitlines()
    if not lines or not lines[0].lower().startswith("subject:"):
        raise ValueError(f"{path} must start with a 'Subject: ...' line")
    subject = lines[0].split(":", 1)[1].strip()
    body = "\n".join(lines[1:]).lstrip("\n")
    return subject, body
