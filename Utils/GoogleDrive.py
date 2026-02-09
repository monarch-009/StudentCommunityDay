from google.oauth2 import service_account
from googleapiclient.discovery import build
import time

SCOPES = ['https://www.googleapis.com/auth/drive.readonly']
SERVICE_ACCOUNT_FILE = 'creds/drive.json'

credentials = service_account.Credentials.from_service_account_file(
    SERVICE_ACCOUNT_FILE, scopes=SCOPES)

drive_service = build('drive', 'v3', credentials=credentials)

# -------------- CACHE MEMORY --------------
CACHE = {
    "folder_id": None,
    "images": [],
    "timestamp": 0    # last updated time
}

CACHE_TTL = 60 * 5   # 5 minutes cache duration
# -------------------------------------------

def list_images_in_folder(folder_id):
    global CACHE

    # If same folder and cache fresh → return cached
    if (
        CACHE["folder_id"] == folder_id and
        (time.time() - CACHE["timestamp"]) < CACHE_TTL
    ):
        print("Serving from cache")
        return CACHE["images"]

    print("Fetching fresh data from Google Drive API...")

    # Fetch from Google Drive API
    results = drive_service.files().list(
        q=f"'{folder_id}' in parents and trashed=false",
        fields="files(id, name, mimeType)"
    ).execute()

    files = [
        f for f in results.get('files', [])
        if f['mimeType'].startswith('image/')
    ]

    urls = [f"https://lh3.googleusercontent.com/d/{f['id']}=w2000" for f in files]

    # Update cache
    CACHE["folder_id"] = folder_id
    CACHE["images"] = urls
    CACHE["timestamp"] = time.time()

    return urls