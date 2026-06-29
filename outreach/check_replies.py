"""Poll Gmail for replies to outstanding outreach emails.

Usage:
    python -m outreach.check_replies                # check all 'sent' contacts
    python -m outreach.check_replies --no-classify  # don't call Claude

Requires ANTHROPIC_API_KEY for reply classification (otherwise category='unknown').
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys

from . import db, gmail_client

CLASSIFY_MODEL = "claude-haiku-4-5-20251001"

CLASSIFY_PROMPT = """You classify replies to cold job-outreach emails.

Categories:
- "interested"   — recruiter/hiring manager wants to chat, schedule a call, asks for portfolio, asks follow-up questions.
- "rejection"    — polite no, not hiring, not a fit, position filled.
- "auto_reply"   — out-of-office, vacation autoresponder, "I'm away until ...".
- "forwarded"    — they forwarded to a colleague / referred you elsewhere.
- "other"        — anything else (unclear, spam, bounce).

Return strict JSON: {"category": "...", "summary": "one short sentence"}

Reply snippet:
---
{snippet}
---
"""


def classify(snippet: str) -> tuple[str, str]:
    if not os.environ.get("ANTHROPIC_API_KEY"):
        return "unknown", snippet[:120]
    try:
        from anthropic import Anthropic
    except ImportError:
        return "unknown", snippet[:120]

    client = Anthropic()
    resp = client.messages.create(
        model=CLASSIFY_MODEL,
        max_tokens=200,
        messages=[{"role": "user", "content": CLASSIFY_PROMPT.format(snippet=snippet[:2000])}],
    )
    text = "".join(b.text for b in resp.content if getattr(b, "type", None) == "text").strip()
    # Strip code fences if any.
    if text.startswith("```"):
        text = text.strip("`")
        if text.lower().startswith("json"):
            text = text[4:].lstrip()
    try:
        data = json.loads(text)
        return str(data.get("category", "other")), str(data.get("summary", ""))[:240]
    except json.JSONDecodeError:
        return "other", snippet[:120]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("--no-classify", action="store_true", help="Skip Claude classification")
    args = parser.parse_args()

    db.init()
    waiting = db.awaiting_reply()
    if not waiting:
        print("No outstanding sent emails to check.")
        return

    print(f"Checking {len(waiting)} thread(s) for replies…")
    found = 0
    for row in waiting:
        try:
            reply = gmail_client.thread_has_reply_from(row["gmail_thread_id"], row["email"])
        except Exception as e:
            print(f"  ✗ {row['email']}: {e}", file=sys.stderr)
            continue
        if not reply:
            continue
        if args.no_classify:
            category, summary = "unknown", reply["snippet"][:120]
        else:
            category, summary = classify(reply["snippet"])
        reply_at = dt.datetime.fromtimestamp(
            reply["internal_date_ms"] / 1000, tz=dt.timezone.utc
        ).isoformat(timespec="seconds")
        db.mark_replied(row["email"], reply_at=reply_at, category=category, summary=summary)
        found += 1
        print(f"  ✓ {row['email']}  →  {category}: {summary}")

    print(f"Done. {found} new repl{'y' if found == 1 else 'ies'}.")


if __name__ == "__main__":
    main()
