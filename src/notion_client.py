import os

import requests

from .constants import NOTION_DB_ENV, NOTION_VERSION

BASE = "https://api.notion.com/v1"


def _headers() -> dict:
    return {
        "Authorization": f"Bearer {os.environ['NOTION_API_KEY']}",
        "Notion-Version": NOTION_VERSION,
        "Content-Type": "application/json",
    }


def _db_id(database: str) -> str:
    return os.environ[NOTION_DB_ENV[database]]


def query_database(database: str, filter: dict | None = None, sorts: list | None = None) -> dict:
    body = {}
    if filter:
        body["filter"] = filter
    if sorts:
        body["sorts"] = sorts
    r = requests.post(f"{BASE}/databases/{_db_id(database)}/query", headers=_headers(), json=body, timeout=30)
    r.raise_for_status()
    return r.json()


def create_page(database: str, properties: dict) -> dict:
    body = {"parent": {"database_id": _db_id(database)}, "properties": properties}
    r = requests.post(f"{BASE}/pages", headers=_headers(), json=body, timeout=30)
    r.raise_for_status()
    return r.json()


def update_page(page_id: str, properties: dict) -> dict:
    r = requests.patch(f"{BASE}/pages/{page_id}", headers=_headers(), json={"properties": properties}, timeout=30)
    r.raise_for_status()
    return r.json()
