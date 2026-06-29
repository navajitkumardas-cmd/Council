"""Send in-thread follow-ups to contacts who haven't replied yet.

Usage:
    python -m outreach.followup                  # send follow-ups due now
    python -m outreach.followup --days 7         # threshold (default 5 days)
    python -m outreach.followup --max 2          # cap follow-ups per contact (default 2)
    python -m outreach.followup --dry-run
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import sys
import time
from pathlib import Path

from . import db, gmail_client, template

ROOT = Path(__file__).parent
FOLLOWUP_TEMPLATE = ROOT / "templates" / "followup.md"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("--days", type=int, default=5, help="Days since last contact before follow-up (default 5)")
    parser.add_argument("--max", dest="max_followups", type=int, default=2, help="Max follow-ups per contact")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--delay", type=float, default=4.0)
    args = parser.parse_args()

    db.init()

    due = db.needing_followup(days=args.days, max_followups=args.max_followups)
    if not due:
        print("No follow-ups due.")
        return

    subject_tmpl, body_tmpl = template.load_template(FOLLOWUP_TEMPLATE)
    sender = os.environ.get("OUTREACH_FROM") or (
        gmail_client.get_profile_email() if not args.dry_run else "you@example.com"
    )

    print(f"Sending {len(due)} follow-up(s) from {sender}")
    for i, row in enumerate(due, 1):
        ctx = {
            "first_name": (row["name"] or "").split()[0] if row["name"] else "",
            "name": row["name"] or "",
            "company": row["company"] or "",
            "role": row["role"] or "",
            "custom_note": row["custom_note"] or "",
            "followup_number": row["followup_count"] + 1,
        }
        try:
            subject = template.render(subject_tmpl, ctx)
            body = template.render(body_tmpl, ctx)
        except KeyError as e:
            print(f"  [{i}] SKIP {row['email']}: {e}")
            continue

        print(f"  [{i}/{len(due)}] {row['email']}  —  follow-up #{ctx['followup_number']}")

        if args.dry_run:
            print("    " + body.replace("\n", "\n    "))
            continue

        try:
            gmail_client.send_reply(
                sender=sender,
                to=row["email"],
                subject=subject,
                body=body,
                thread_id=row["gmail_thread_id"],
                in_reply_to_message_id=row["gmail_message_id"],
            )
        except Exception as e:
            print(f"    ✗ {e}", file=sys.stderr)
            continue
        db.mark_followup(row["email"], sent_at=dt.datetime.utcnow().isoformat(timespec="seconds"))
        if i < len(due):
            time.sleep(args.delay)

    print("Done.")


if __name__ == "__main__":
    main()
