"""
Работа с Google Drive и Google Sheets через сервисный аккаунт.
"""
import json
import io
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseUpload

import config

SCOPES = [
    "https://www.googleapis.com/auth/drive",
    "https://www.googleapis.com/auth/spreadsheets",
]


def _get_credentials():
    info = json.loads(config.GOOGLE_SERVICE_ACCOUNT_JSON)
    return service_account.Credentials.from_service_account_info(info, scopes=SCOPES)


def get_drive_service():
    creds = _get_credentials()
    return build("drive", "v3", credentials=creds)


def get_sheets_service():
    creds = _get_credentials()
    return build("sheets", "v4", credentials=creds)


def create_folder(name: str, parent_id: str) -> str:
    """Создаёт папку внутри parent_id и возвращает её ID."""
    service = get_drive_service()
    file_metadata = {
        "name": name,
        "mimeType": "application/vnd.google-apps.folder",
        "parents": [parent_id],
    }
    folder = service.files().create(body=file_metadata, fields="id").execute()
    return folder["id"]


def find_folder(name: str, parent_id: str) -> str | None:
    """Ищет папку по имени внутри parent_id. Возвращает ID или None."""
    service = get_drive_service()
    query = (
        f"name = '{name}' and mimeType = 'application/vnd.google-apps.folder' "
        f"and '{parent_id}' in parents and trashed = false"
    )
    results = service.files().list(q=query, fields="files(id, name)").execute()
    files = results.get("files", [])
    return files[0]["id"] if files else None


def get_or_create_project_folder(project_name: str) -> str:
    """Находит папку проекта или создаёт новую."""
    existing = find_folder(project_name, config.FOLDER_PROJECTS)
    if existing:
        return existing
    return create_folder(project_name, config.FOLDER_PROJECTS)


def upload_file(local_path: str, filename: str, parent_id: str, mime_type: str) -> dict:
    """Загружает файл в указанную папку на Drive. Возвращает {id, webViewLink}."""
    service = get_drive_service()
    file_metadata = {"name": filename, "parents": [parent_id]}
    media = MediaIoBaseUpload(
        io.FileIO(local_path, "rb"), mimetype=mime_type, resumable=True
    )
    file = (
        service.files()
        .create(body=file_metadata, media_body=media, fields="id, webViewLink")
        .execute()
    )
    return file


def append_row(sheet_name: str, values: list) -> None:
    """Добавляет строку в конец указанного листа таблицы метрик."""
    service = get_sheets_service()
    body = {"values": [values]}
    service.spreadsheets().values().append(
        spreadsheetId=config.SPREADSHEET_ID,
        range=f"{sheet_name}!A:A",
        valueInputOption="USER_ENTERED",
        insertDataOption="INSERT_ROWS",
        body=body,
    ).execute()


def read_sheet(sheet_name: str) -> list:
    """Читает все строки указанного листа."""
    service = get_sheets_service()
    result = (
        service.spreadsheets()
        .values()
        .get(spreadsheetId=config.SPREADSHEET_ID, range=f"{sheet_name}!A:Z")
        .execute()
    )
    return result.get("values", [])
