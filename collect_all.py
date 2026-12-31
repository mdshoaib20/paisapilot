"""PaisaPilot - YouTube Data Collection
Categories: Skincare, Fitness, Drinks, Food
Output: videos_all.csv
"""

import time
from datetime import datetime, timezone
import pandas as pd
import requests

# ==============================
# SETTINGS
# ==============================

KEY = open(
    "key.txt",
    encoding="utf-8-sig"
).read().strip()

PER_CATEGORY = 30

QUERIES = {
    "fitness": [
        "fitness workout Hindi",
        "gym fitness India",
        "home workout India",
        "fitness training Hindi"
    ],

    "drinks": [
        "energy drink review India",
        "healthy drinks India",
        "beverage review Hindi",
        "protein shake review India"
    ],

    "food": [
        "street food India vlog",
        "easy recipe Hindi",
        "snack review India",
        "Odia food recipe"
    ]
}


# ==============================
# API REQUEST WITH AUTO RETRY
# ==============================

def get(endpoint, **params):

    for attempt in range(5):

        try:

            r = requests.get(
                "https://www.googleapis.com/youtube/v3/"
                + endpoint,
                params=params,
                headers={"X-Goog-Api-Key": KEY},
                timeout=60
            )

            if r.status_code == 429 or r.status_code >= 500:
                raise requests.exceptions.HTTPError(
                    f"Temporary API error: {r.status_code}"
                )

            if r.status_code != 200:
                raise RuntimeError(
                    r.json().get("error", {}).get(
                        "message", f"API error {r.status_code}"
                    )
                )

            return r.json()

        except requests.exceptions.RequestException:

            if attempt == 4:
                raise RuntimeError(
                    "Connection failed after 5 attempts."
                ) from None

            wait = 5 * (attempt + 1)

            print(
                f"Connection failed. "
                f"Retry {attempt + 1}/5 in {wait}s..."
            )

            time.sleep(wait)


# ==============================
# LOAD EXISTING SKINCARE DATA
# ==============================

old = pd.read_csv("videos.csv")

old["category"] = "skincare"

seen_videos = set(old.video_id)

number = (
    old.creator.str.split("_")
    .str[1]
    .astype(int)
    .max()
)

now = datetime.now(timezone.utc).isoformat()

used_channels = set()
rows = []


# ==============================
# COLLECT NEW CATEGORIES
# ==============================

for category, queries in QUERIES.items():

    print(f"\nCollecting {category} data...")

    found = []

    for q in queries:

        data = get(
            "search",
            part="snippet",
            q=q,
            type="video",
            regionCode="IN",
            maxResults=50
        )

        ids = [
            i["snippet"]["channelId"]
            for i in data["items"]
        ]

        found.append(list(dict.fromkeys(ids)))

    mixed = [
        f[i]
        for i in range(50)
        for f in found
        if i < len(f)
    ]

    candidates = [
        c for c in dict.fromkeys(mixed)
        if c not in used_channels
    ][:50]

    if not candidates:
        continue

    channels = get(
        "channels",
        part="contentDetails,statistics",
        id=",".join(candidates),
        maxResults=50
    )["items"]

    added = 0

    for ch in channels:

        if added >= PER_CATEGORY:
            break

        try:

            playlist = ch["contentDetails"][
                "relatedPlaylists"
            ]["uploads"]

            video_ids = []
            token = None

            # Maximum 150 videos per creator

            for page in range(3):

                data = get(
                    "playlistItems",
                    part="contentDetails",
                    playlistId=playlist,
                    maxResults=50,
                    **(
                        {"pageToken": token}
                        if token else {}
                    )
                )

                video_ids += [
                    i["contentDetails"]["videoId"]
                    for i in data["items"]
                ]

                token = data.get("nextPageToken")

                if not token:
                    break

            # Skip existing creators

            if seen_videos & set(video_ids):
                continue

            mine = []

            for start in range(0, len(video_ids), 50):

                data = get(
                    "videos",
                    part="snippet,statistics,contentDetails",
                    id=",".join(
                        video_ids[start:start + 50]
                    )
                )

                for v in data["items"]:

                    s = v["snippet"]
                    stats = v.get("statistics", {})

                    mine.append({
                        "video_id": v["id"],
                        "published": s["publishedAt"],
                        "title": s["title"],
                        "duration": v["contentDetails"].get(
                            "duration"
                        ),
                        "views": stats.get("viewCount"),
                        "likes": stats.get("likeCount"),
                        "comments": stats.get("commentCount"),
                        "subscribers_now": ch["statistics"].get(
                            "subscriberCount"
                        ),
                        "collected_at": now,
                        "category": category
                    })

        except RuntimeError as error:

            print(f"Channel skipped: {error}")
            continue

        if not mine:
            continue

        number += 1
        added += 1

        used_channels.add(ch["id"])
        seen_videos.update(video_ids)

        rows += [
            {"creator": f"Creator_{number}", **m}
            for m in mine
        ]

        print(
            f"{category}: Creator_{number} done"
        )

    # Save progress after each category

    everything = pd.concat(
        [old, pd.DataFrame(rows)],
        ignore_index=True
    )

    everything.to_csv("videos_all.csv", index=False)

    print(f"{category} saved successfully!")


# ==============================
# FINAL SAVE
# ==============================

everything = pd.concat(
    [old, pd.DataFrame(rows)],
    ignore_index=True
)

everything.to_csv("videos_all.csv", index=False)

print("\n==============================")
print("Saved videos_all.csv")
print("==============================")

print("\nCreators per category:")
print(everything.groupby("category").creator.nunique())

print("\nVideos per category:")
print(everything.groupby("category").size())

print("\nTotal videos:", len(everything))