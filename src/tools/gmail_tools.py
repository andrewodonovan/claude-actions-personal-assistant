import base64
import os
from email.mime.text import MIMEText

from claude_agent_sdk import tool

from ..google_auth import gmail_service

HEADER_NAMES = ["From", "To", "Cc", "Subject", "Date"]


def _extract_plain_text(payload: dict) -> str:
    if payload.get("mimeType") == "text/plain" and payload.get("body", {}).get("data"):
        return base64.urlsafe_b64decode(payload["body"]["data"]).decode("utf-8", errors="replace")
    for part in payload.get("parts", []):
        text = _extract_plain_text(part)
        if text:
            return text
    return ""


@tool(
    "search_gmail",
    "Search Gmail using Gmail search syntax (e.g. 'after:2026/8/13 is:unread', 'from:x@y.com subject:\"foo\"'). "
    "Returns id, From, To, Cc, Subject, Date and a snippet for each match.",
    {"query": str, "max_results": int},
)
async def search_gmail(args: dict) -> dict:
    svc = gmail_service()
    resp = svc.users().messages().list(
        userId="me", q=args["query"], maxResults=args.get("max_results", 20)
    ).execute()
    items = []
    for m in resp.get("messages", []):
        msg = svc.users().messages().get(
            userId="me", id=m["id"], format="metadata", metadataHeaders=HEADER_NAMES
        ).execute()
        headers = {h["name"]: h["value"] for h in msg["payload"]["headers"]}
        items.append({"id": m["id"], **headers, "snippet": msg.get("snippet", "")})
    return {"content": [{"type": "text", "text": str(items)}]}


@tool("get_gmail_message", "Fetch the full plain-text body of a Gmail message by id", {"message_id": str})
async def get_gmail_message(args: dict) -> dict:
    svc = gmail_service()
    msg = svc.users().messages().get(userId="me", id=args["message_id"], format="full").execute()
    body = _extract_plain_text(msg["payload"])
    return {"content": [{"type": "text", "text": body}]}


@tool("send_email", "Send an email to Andrew's own address with the given subject and plain-text body", {"subject": str, "body": str})
async def send_email(args: dict) -> dict:
    svc = gmail_service()
    msg = MIMEText(args["body"])
    # always sends to RECIPIENT_EMAIL, never a model-supplied address, so a prompt-injected
    # email body can't redirect where mail goes
    msg["to"] = os.environ["RECIPIENT_EMAIL"]
    msg["subject"] = args["subject"]
    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    svc.users().messages().send(userId="me", body={"raw": raw}).execute()
    return {"content": [{"type": "text", "text": "sent"}]}
