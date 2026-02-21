"""
Google Drive integration using OAuth2.
Authenticates using credentials.json and stores token in token.json.
"""

import os
import io
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

SCOPES = ["https://www.googleapis.com/auth/drive.readonly"]

SUPPORTED_MIME_TYPES = {
    "application/pdf": ".pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": ".docx",
    "text/plain": ".txt",
    # Google Docs — export as plain text
    "application/vnd.google-apps.document": ".txt",
}


def _get_service():
    """Authenticate and return a Google Drive service object."""
    creds = None

    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists("credentials.json"):
                raise FileNotFoundError(
                    "credentials.json not found. Download it from Google Cloud Console "
                    "(APIs & Services > Credentials > OAuth 2.0 Client IDs)."
                )
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
        with open("token.json", "w") as token:
            token.write(creds.to_json())

    return build("drive", "v3", credentials=creds)


def list_drive_files(folder_id: str) -> list[dict]:
    """
    List supported files inside a Google Drive folder.
    Returns a list of dicts with 'id', 'name', 'mimeType'.
    """
    service = _get_service()

    mime_query = " or ".join(
        [f"mimeType='{m}'" for m in SUPPORTED_MIME_TYPES.keys()]
    )
    query = f"({mime_query}) and trashed=false"
    if folder_id:
        query = f"'{folder_id}' in parents and ({mime_query}) and trashed=false"

    results = service.files().list(
        q=query,
        pageSize=50,
        fields="files(id, name, mimeType)"
    ).execute()

    return results.get("files", [])


def download_file(file_id: str) -> tuple[bytes, str]:
    """
    Download a file from Google Drive by ID.
    Returns (file_bytes, mime_type).
    Google Docs are exported as plain text.
    """
    service = _get_service()

    # Get file metadata
    meta = service.files().get(fileId=file_id, fields="mimeType, name").execute()
    mime = meta["mimeType"]

    buffer = io.BytesIO()

    if mime == "application/vnd.google-apps.document":
        # Export Google Docs as plain text
        request = service.files().export_media(fileId=file_id, mimeType="text/plain")
        mime = "text/plain"
    else:
        request = service.files().get_media(fileId=file_id)

    downloader = MediaIoBaseDownload(buffer, request)
    done = False
    while not done:
        _, done = downloader.next_chunk()

    return buffer.getvalue(), mime
