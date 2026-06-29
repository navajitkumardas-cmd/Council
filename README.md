# Council — Job Outreach Tool

Bulk-send personalized job-inquiry emails from your own Gmail with your CV
attached, then track replies (and auto-classify them) so you only spend time
on the responses that matter.

Each email is sent as a separate, personalized message — not a BCC blast —
so it lands in inboxes like a real person wrote it, and replies come back
into the same Gmail thread.

## What's in the box

| Script | What it does |
|---|---|
| `outreach/send.py` | Reads `recipients.csv`, renders the template per recipient, sends via Gmail API with `cv.pdf` attached, logs Gmail thread IDs to SQLite. |
| `outreach/check_replies.py` | Polls each tracked thread for replies and classifies them (interested / rejection / auto-reply / forwarded / other) with Claude Haiku. |
| `outreach/followup.py` | Sends an in-thread follow-up to anyone who hasn't replied after N days (default 5), capped at 2 follow-ups. |
| `outreach/status.py` | CLI dashboard: counts by status, list of replies, recent activity. |

State lives in `outreach/outreach.db` (SQLite). Templates live in
`outreach/templates/`.

## One-time setup

### 1. Install dependencies

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Enable the Gmail API

1. Go to https://console.cloud.google.com/ → create a project (or pick one).
2. APIs & Services → **Enable APIs** → search **Gmail API** → Enable.
3. APIs & Services → **OAuth consent screen** → External → fill the basics →
   add yourself as a test user.
4. APIs & Services → **Credentials** → **Create credentials** → **OAuth client
   ID** → application type **Desktop app**.
5. Download the JSON and save it as `outreach/credentials.json`.

The first time you run `send.py`, a browser window opens to grant access; a
`token.json` is written next to it so future runs are non-interactive.

### 3. Drop in your CV

Place your CV at `outreach/cv.pdf`.

### 4. (Optional) Enable Claude reply classification

```bash
export ANTHROPIC_API_KEY=sk-ant-…
```

Without this, replies are still tracked — they just get `category="unknown"`.

## Daily use

```bash
# 1. Edit recipients.csv  (use recipients.example.csv as a starting point)
cp outreach/recipients.example.csv outreach/recipients.csv
$EDITOR outreach/recipients.csv

# 2. Edit the template
$EDITOR outreach/templates/email.md

# 3. Dry-run to preview the rendered emails
python -m outreach.send --import outreach/recipients.csv --dry-run

# 4. Send (rate-limited to 1 every 4s by default; tune with --delay)
python -m outreach.send --limit 10

# 5. Check for replies (run this once a day, or on a cron)
python -m outreach.check_replies

# 6. Send follow-ups to non-responders after 5 days
python -m outreach.followup --days 5

# 7. See where you stand
python -m outreach.status
python -m outreach.status --replies
```

## Recipients CSV format

| Column | Required | Notes |
|---|---|---|
| `email` | ✅ | Recipient address |
| `name` | ✅ | Full name; `{{first_name}}` is derived from it |
| `company` |  | Used in subject/body |
| `role` |  | Used in subject/body |
| `custom_note` |  | One sentence that's *specific* to them — the difference between cold and cared-about. Spend the time here. |

## Template placeholders

Inside `templates/email.md` and `templates/followup.md`:

- `{{first_name}}`, `{{name}}`
- `{{company}}`, `{{role}}`
- `{{custom_note}}`
- `{{followup_number}}` (follow-up template only)

The renderer errors out (and skips that contact) if a placeholder it needs is
empty — so you can't accidentally send "Hi {{first_name}}".

## Best practices

- **Personalize `custom_note` per contact.** This is what makes it not feel
  like a blast.
- **Send in small batches** (10–20 at a time) over several days. Gmail's
  per-day send limits are generous but reputational signals are not.
- **Use your own Gmail.** A personal/Workspace inbox with real history
  delivers far better than a fresh address.
- **Follow up at most twice.** The default cap exists for a reason.

## Why a custom script vs. a SaaS tool?

Tools like Instantly or Lemlist are great if you want warm-up + sequences +
analytics out of the box. This script trades that polish for:

- Full control over the template and the per-recipient personalization line
  (you can extend `send.py` to AI-generate `custom_note` per contact).
- No third party touching your CV or recipient list.
- Free (besides Anthropic API costs for classification — pennies).

## Project layout

```
outreach/
  send.py
  check_replies.py
  followup.py
  status.py
  db.py
  gmail_client.py
  template.py
  templates/
    email.md
    followup.md
  recipients.example.csv
  # Not committed:
  credentials.json     # OAuth client from Google Cloud
  token.json           # Created on first run
  recipients.csv       # Your real recipients
  cv.pdf               # Your CV
  outreach.db          # Local state
```
