"""Gmail API client: auth, send, and reply polling."""
from __future__ import annotations

import base64
import mimetypes
from email.message import EmailMessage
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = [
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.modify",
]

ROOT = Path(__file__).parent
CREDENTIALS_PATH = ROOT / "credentials.json"
TOKEN_PATH = ROOT / "token.json"


def _load_creds() -> Credentials:
    creds = None
    if TOKEN_PATH.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not CREDENTIALS_PATH.exists():
                raise FileNotFoundError(
                    f"Missing {CREDENTIALS_PATH}. Download an OAuth client ID "
                    "(Desktop app) from Google Cloud Console and save it there. "
                    "See README.md."
                )
            flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_PATH), SCOPES)
            creds = flow.run_local_server(port=0)
        TOKEN_PATH.write_text(creds.to_json())
    return creds


def service():
    return build("gmail", "v1", credentials=_load_creds(), cache_discovery=False)


def _build_message(
    *,
    sender: str,
    to: str,
    subject: str,
    body: str,
    attachments: list[Path] | None = None,
    in_reply_to: str | None = None,
    references: str | None = None,
) -> dict:
    msg = EmailMessage()
    msg["From"] = sender
    msg["To"] = to
    msg["Subject"] = subject
    if in_reply_to:
        msg["In-Reply-To"] = in_reply_to
    if references:
        msg["References"] = references
    msg.set_content(body)

    for path in attachments or []:
        ctype, encoding = mimetypes.guess_type(str(path))
        if ctype is None or encoding is not None:
            ctype = "application/octet-stream"
        maintype, subtype = ctype.split("/", 1)
        msg.add_attachment(
            path.read_bytes(),
            maintype=maintype,
            subtype=subtype,
            filename=path.name,
        )

    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    return {"raw": raw}


def send_new(
    *,
    sender: str,
    to: str,
    subject: str,
    body: str,
    attachments: list[Path] | None = None,
) -> tuple[str, str]:
    """Send a new email. Returns (thread_id, message_id)."""
    payload = _build_message(
        sender=sender, to=to, subject=subject, body=body, attachments=attachments
    )
    sent = service().users().messages().send(userId="me", body=payload).execute()
    return sent["threadId"], sent["id"]


def send_reply(
    *,
    sender: str,
    to: str,
    subject: str,
    body: str,
    thread_id: str,
    in_reply_to_message_id: str,
) -> str:
    """Send a follow-up in an existing thread. Returns new message id."""
    # Look up the RFC822 Message-Id header of the original message.
    original = (
        service()
        .users()
        .messages()
        .get(userId="me", id=in_reply_to_message_id, format="metadata", metadataHeaders=["Message-Id"])
        .execute()
    )
    headers = {h["name"].lower(): h["value"] for h in original.get("payload", {}).get("headers", [])}
    rfc_msgid = headers.get("message-id", "")

    payload = _build_message(
        sender=sender,
        to=to,
        subject=subject if subject.lower().startswith("re:") else f"Re: {subject}",
        body=body,
        in_reply_to=rfc_msgid,
        references=rfc_msgid,
    )
    payload["threadId"] = thread_id
    sent = service().users().messages().send(userId="me", body=payload).execute()
    return sent["id"]


def thread_has_reply_from(thread_id: str, recipient_email: str) -> dict | None:
    """If recipient has replied in this thread, return the latest reply message
    metadata as {date, snippet}. Otherwise None."""
    thread = service().users().threads().get(userId="me", id=thread_id, format="full").execute()
    latest = None
    for msg in thread.get("messages", []):
        headers = {h["name"].lower(): h["value"] for h in msg.get("payload", {}).get("headers", [])}
        from_header = headers.get("from", "").lower()
        if recipient_email.lower() in from_header:
            latest = {
                "date": headers.get("date", ""),
                "snippet": msg.get("snippet", ""),
                "internal_date_ms": int(msg.get("internalDate", "0")),
            }
    return latest


def get_profile_email() -> str:
    return service().users().getProfile(userId="me").execute()["emailAddress"]
