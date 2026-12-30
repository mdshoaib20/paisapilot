import requests
import pandas as pd
from datetime import datetime, timezone

KEY = open("key.txt", encoding="utf-8-sig").read().strip()

def get(endpoint, **params):
    r = requests.get("https://www.googleapis.com/youtube/v3/" + endpoint,
                     params=params, headers={"X-Goog-Api-Key": KEY}, timeout=30)
    if r.status_code != 200:
        raise RuntimeError(r.json()["error"]["message"])
    return r.json()

# 1. Find Indian skincare channels
queries = ["skincare routine Hindi", "sunscreen review India",
           "college skincare India", "dermatologist skincare Hindi",
           "Odia skincare"]
channel_ids = []
for q in queries:
    data = get("search", part="snippet", q=q, type="video",
               regionCode="IN", maxResults=50)
    for item in data["items"]:
        cid = item["snippet"]["channelId"]
        if cid not in channel_ids:
            channel_ids.append(cid)

channels = get("channels", part="contentDetails,statistics",
               id=",".join(channel_ids[:50]), maxResults=50)["items"]

# 2. Collect each channel's recent videos
rows = []
now = datetime.now(timezone.utc).isoformat()
for number, ch in enumerate(channels, start=1):
    playlist = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    video_ids, token = [], None
    try:
        for page in range(3):  # up to 150 videos
            data = get("playlistItems", part="contentDetails",
                       playlistId=playlist, maxResults=50,
                       **({"pageToken": token} if token else {}))
            video_ids += [i["contentDetails"]["videoId"] for i in data["items"]]
            token = data.get("nextPageToken")
            if not token:
                break
        for start in range(0, len(video_ids), 50):
            data = get("videos", part="snippet,statistics,contentDetails",
                       id=",".join(video_ids[start:start + 50]))
            for v in data["items"]:
                s, stats = v["snippet"], v["statistics"]
                rows.append({
                    "creator": f"Creator_{number}",
                    "video_id": v["id"],
                    "published": s["publishedAt"],
                    "title": s["title"],
                    "duration": v["contentDetails"]["duration"],
                    "views": stats.get("viewCount"),
                    "likes": stats.get("likeCount"),
                    "comments": stats.get("commentCount"),
                    "subscribers_now": ch["statistics"].get("subscriberCount"),
                    "collected_at": now,
                })
        print(f"Creator_{number}: done")
    except RuntimeError as error:
        print(f"Creator_{number}: skipped ({error})")

df = pd.DataFrame(rows)
df.to_csv("videos.csv", index=False)
print("Saved", len(df), "videos from", df["creator"].nunique(), "creators")