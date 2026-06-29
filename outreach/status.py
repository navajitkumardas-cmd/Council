"""Print a dashboard of outreach progress.

Usage:
    python -m outreach.status
    python -m outreach.status --replies     # only show replies
"""
from __future__ import annotations

import argparse
from collections import Counter

from . import db


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("--replies", action="store_true", help="Show only replies")
    args = parser.parse_args()

    db.init()
    rows = db.all_contacts()

    if not rows:
        print("No contacts yet. Import some: python -m outreach.send --import recipients.csv")
        return

    counts = Counter(r["status"] for r in rows)
    interested = sum(1 for r in rows if r["reply_category"] == "interested")
    rejections = sum(1 for r in rows if r["reply_category"] == "rejection")
    autos = sum(1 for r in rows if r["reply_category"] == "auto_reply")

    print(f"Total contacts:    {len(rows)}")
    print(f"  pending:         {counts.get('pending', 0)}")
    print(f"  sent (awaiting): {counts.get('sent', 0)}")
    print(f"  replied:         {counts.get('replied', 0)}")
    if counts.get("replied", 0):
        print(f"    interested:    {interested}")
        print(f"    rejection:     {rejections}")
        print(f"    auto-reply:    {autos}")
        print(f"    other/forwarded: {counts.get('replied', 0) - interested - rejections - autos}")
    print()

    if args.replies:
        replies = [r for r in rows if r["status"] == "replied"]
        if not replies:
            print("No replies yet.")
            return
        print("REPLIES")
        print("-" * 72)
        for r in replies:
            print(f"  {r['reply_category']:11}  {r['email']:35}  ({r['company'] or '—'})")
            if r["reply_summary"]:
                print(f"               {r['reply_summary']}")
        return

    # Recent activity (last 10)
    print("RECENT")
    print("-" * 72)
    recent = [r for r in rows if r["sent_at"]][:10]
    for r in recent:
        marker = {"sent": "→", "replied": "←"}.get(r["status"], " ")
        tail = ""
        if r["status"] == "replied":
            tail = f"  [{r['reply_category']}]"
        elif r["followup_count"]:
            tail = f"  [+{r['followup_count']} follow-up]"
        print(f"  {marker} {r['sent_at'][:10]}  {r['email']:35}  {r['company'] or '—'}{tail}")


if __name__ == "__main__":
    main()
