"""Makes a small MADE-UP videos.csv so the code can be run without real YouTube data.
Results from it mean nothing. It never overwrites an existing videos.csv."""
from pathlib import Path

import numpy as np
import pandas as pd

if Path("videos.csv").exists():
    raise SystemExit("videos.csv already exists, so nothing was changed.")

rng = np.random.default_rng(1)
titles = ["sunscreen review for college", "acne routine at home", "niacinamide serum test",
          "moisturiser for oily skin", "glow skin routine", "my daily vlog",
          "स्किन केयर सनस्क्रीन", "face wash comparison"]
start = pd.Timestamp("2026-01-01", tz="UTC")
rows = []
for c in range(1, 31):
    size = rng.uniform(7, 12)
    subscribers = int(np.exp(size + rng.uniform(0.5, 2)))
    for k in range(80):
        views = int(np.exp(size + rng.normal(0, 0.8)))
        seconds = int(rng.choice([30, 45, 60, 300, 600]))
        rows.append({"creator": f"Creator_{c}", "video_id": f"sample_{c}_{k}",
                     "published": (start + pd.Timedelta(days=k * 4, hours=c)).isoformat(),
                     "title": str(rng.choice(titles)), "duration": f"PT{seconds}S",
                     "views": views, "likes": int(views * rng.uniform(0.01, 0.06)),
                     "comments": int(views * 0.002), "subscribers_now": subscribers,
                     "collected_at": "2026-12-27T00:00:00+00:00"})
pd.DataFrame(rows).to_csv("videos.csv", index=False)
print("Made a sample videos.csv with", len(rows), "made-up videos.")
