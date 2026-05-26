import os
import json
import google_auth_oauthlib.flow
import googleapiclient.discovery
import googleapiclient.http
import google.auth.transport.requests
import pickle

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VIDEO_DIR = os.path.join(BASE_DIR, "output", "video")
DIVIDER_JSON = os.path.join(BASE_DIR, "output", "Divider.json")
CLIENT_SECRET = os.path.join(BASE_DIR, "client_secret.json")
TOKEN_FILE = os.path.join(BASE_DIR, "token.pickle")

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

# ---------- AUTH ----------
credentials = None
if os.path.exists(TOKEN_FILE):
    with open(TOKEN_FILE, "rb") as token:
        credentials = pickle.load(token)

if not credentials or not credentials.valid:
    if credentials and credentials.expired and credentials.refresh_token:
        credentials.refresh(google.auth.transport.requests.Request())
    else:
        flow = google_auth_oauthlib.flow.InstalledAppFlow.from_client_secrets_file(
            CLIENT_SECRET, SCOPES
        )
        credentials = flow.run_local_server(port=0)

    with open(TOKEN_FILE, "wb") as token:
        pickle.dump(credentials, token)

youtube = googleapiclient.discovery.build("youtube", "v3", credentials=credentials)

# ---------- LOAD METADATA ----------
with open(DIVIDER_JSON, "r", encoding="utf-8") as f:
    clips = json.load(f)

# ---------- UPLOAD ----------
for idx, clip in enumerate(clips, start=1):
    video_path = os.path.join(VIDEO_DIR, f"clip_{idx}.mp4")
    if not os.path.exists(video_path):
        continue

    title = clip["caption"][:95]
    description = clip["caption"] + "\n\n#" + " #".join(clip["hashtags"])

    request = youtube.videos().insert(
        part="snippet,status",
        body={
            "snippet": {
                "title": title,
                "description": description,
                "categoryId": "22"
            },
            "status": {
                "privacyStatus": "public",
                "selfDeclaredMadeForKids": False
            }
        },
        media_body=googleapiclient.http.MediaFileUpload(
            video_path, chunksize=-1, resumable=True
        )
    )

    response = request.execute()
    print(f"Uploaded: {video_path} → https://youtube.com/watch?v={response['id']}")

print("✅ All uploads completed")
