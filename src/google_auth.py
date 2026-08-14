import os

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

from .constants import GOOGLE_SCOPES


def _credentials() -> Credentials:
    return Credentials(
        token=None,
        refresh_token=os.environ["GOOGLE_REFRESH_TOKEN"],
        token_uri="https://oauth2.googleapis.com/token",
        client_id=os.environ["GOOGLE_CLIENT_ID"],
        client_secret=os.environ["GOOGLE_CLIENT_SECRET"],
        scopes=GOOGLE_SCOPES,
    )


def gmail_service():
    return build("gmail", "v1", credentials=_credentials())


def calendar_service():
    return build("calendar", "v3", credentials=_credentials())
