"""Send the initial outreach email to each recipient in recipients.csv.

Usage:
    python -m outreach.send                 # send to all 'pending' contacts
    python -m outreach.send --limit 5       # only send the next 5
    python -m outreach.send --dry-run       # render and print, don't send
    python -m outreach.send --import recipients.csv   # (re)load recipients into DB

Recipients CSV columns:
    email, name, company, role, custom_note

`custom_note` is a free-form sentence used in the template (e.g.
"I loved your Series B announcement about expanding into Europe.").
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import os
import sys
import time
from pathlib import Path

from . import db, gmail_client, template

ROOT = Path(__file__).parent
TEMPLATE_PATH = ROOT / "templates" / "email.md"
CV_PATH = ROOT / "cv.pdf"


def import_csv(path: Path) -> int:
    if not path.exists():
        sys.exit(f"Recipients file not found: {path}")
    n = 0
    with path.open(newline="") as f:
        reader = csv.DictReader(f)
        required = {"email", "name"}
        missing = required - set(reader.fieldnames or [])
        if missing:
            sys.exit(f"Recipients CSV is missing columns: {sorted(missing)}")
        for row in reader:
            row = {k: (v.strip() if isinstance(v, str) else v) for k, v in row.items()}
            if not row.get("email"):
                continue
            db.upsert_contact(
                {
                    "email": row["email"],
                    "name": row.get("name", ""),
                    "company": row.get("company", ""),
                    "role": row.get("role", ""),
                    "custom_note": row.get("custom_note", ""),
                }
            )
            n += 1
    return n


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("--import", dest="import_csv", type=Path, help="Import recipients from CSV before sending")
    parser.add_argument("--limit", type=int, default=None, help="Max emails to send this run")
    parser.add_argument("--dry-run", action="store_true", help="Render but don't send")
    parser.add_argument("--no-cv", action="store_true", help="Skip the CV attachment")
    parser.add_argument("--delay", type=float, default=4.0, help="Seconds between sends (rate-limit kindness)")
    args = parser.parse_args()

    db.init()

    if args.import_csv:
        n = import_csv(args.import_csv)
        print(f"Imported {n} contacts from {args.import_csv}")

    pending = db.pending()
    if args.limit:
        pending = pending[: args.limit]

    if not pending:
        print("No pending contacts. (Did you forget --import recipients.csv?)")
        return

    subject_tmpl, body_tmpl = template.load_template(TEMPLATE_PATH)

    sender = os.environ.get("OUTREACH_FROM") or (
        gmail_client.get_profile_email() if not args.dry_run else "you@example.com"
    )

    attachments = [] if args.no_cv else [CV_PATH] if CV_PATH.exists() else []
    if not attachments and not args.no_cv:
        print(f"⚠️  No CV found at {CV_PATH}. Add it or pass --no-cv to confirm.")
        sys.exit(1)

    print(f"Sending {len(pending)} email(s) from {sender}")
    if attachments:
        print(f"Attaching: {[p.name for p in attachments]}")

    for i, row in enumerate(pending, 1):
        ctx = {
            "first_name": (row["name"] or "").split()[0] if row["name"] else "",
            "name": row["name"] or "",
            "company": row["company"] or "",
            "role": row["role"] or "",
            "custom_note": row["custom_note"] or "",
        }
        try:
            subject = template.render(subject_tmpl, ctx)
            body = template.render(body_tmpl, ctx)
        except KeyError as e:
            print(f"  [{i}] SKIP {row['email']}: {e}")
            continue

        print(f"  [{i}/{len(pending)}] {row['email']}  —  {subject}")

        if args.dry_run:
            print("    " + body.replace("\n", "\n    "))
            print()
            continue

        thread_id, message_id = gmail_client.send_new(
            sender=sender,
            to=row["email"],
            subject=subject,
            body=body,
            attachments=attachments,
        )
        db.mark_sent(
            row["email"],
            thread_id=thread_id,
            message_id=message_id,
            sent_at=dt.datetime.utcnow().isoformat(timespec="seconds"),
        )
        if i < len(pending):
            time.sleep(args.delay)

    print("Done.")


if __name__ == "__main__":
    main()
