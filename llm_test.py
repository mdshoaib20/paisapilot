"""Fair test: a language model guesses views, compared with our model on the SAME videos.
Run it from the project folder. If it stops, run it again and it continues."""
import json
import os
import time

import numpy as np
import pandas as pd
import requests

MODEL = "gemini-3.1-flash-lite"
PER_CREATOR = 4      # up to 4 random test videos for each creator
BATCH = 20           # videos in one request, all from different creators
SAVE = "llm_guesses.csv"

PROMPT = """You forecast YouTube views. For each video you get its title, length, upload time and
the creator's earlier typical (median) and average views. Guess how many views the video had
about two months or less after upload. Use your own judgement.
Reply with JSON only: a list like [{"id": 0, "views": 1000}], one entry for every id.
Videos:
"""


def load_sample():
    t = pd.read_csv("test_predictions.csv")
    t = t.sample(frac=1, random_state=7)
    t = t.assign(round=t.groupby("creator").cumcount())
    return t, t[t["round"] < PER_CREATOR]


def describe(i, r):
    # Only things known before upload. No views, likes or comments of this video.
    return {"id": int(i), "title": str(r.title), "seconds": int(r.duration_s),
            "uploaded": str(r.published)[:16],
            "creator_recent_median_views": int(round(np.expm1(r.base))),
            "creator_recent_average_views": int(round(r.recent_mean))}


def ask(rows, key):
    videos = [describe(i, r) for i, r in rows.iterrows()]
    body = {"contents": [{"parts": [{"text": PROMPT + json.dumps(videos, ensure_ascii=False)}]}],
            "generationConfig": {"responseMimeType": "application/json", "temperature": 0}}
    for wait in [0, 20, 60, 120]:
        time.sleep(wait)
        try:
            r = requests.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",
                headers={"x-goog-api-key": key}, json=body, timeout=90)
            if r.status_code != 200:
                print("  Google said error", r.status_code)
                continue
            text = "".join(p.get("text", "") for p in r.json()["candidates"][0]["content"]["parts"])
            found = {int(x["id"]): float(x["views"]) for x in json.loads(text)}
            return {i: v for i, v in found.items() if i in rows.index and v >= 0}
        except (requests.RequestException, KeyError, IndexError, TypeError, ValueError) as error:
            print("  problem:", type(error).__name__)
    return None


def collect(sample):
    done = pd.read_csv(SAVE).set_index("row")["guess"].to_dict() if os.path.exists(SAVE) else {}
    key = open("gemini_key.txt", encoding="utf-8-sig").read().strip()
    for number, part in sample.groupby("round"):
        for start in range(0, len(part), BATCH):
            rows = part.iloc[start:start + BATCH]
            rows = rows[~rows.index.isin(list(done))]
            if rows.empty:
                continue
            found = ask(rows, key)
            if found is None:
                print("Stopped. Run the script again later; finished guesses are saved.")
                return done
            done.update(found)
            pd.DataFrame({"row": list(done), "guess": list(done.values())}).to_csv(SAVE, index=False)
            print(f"Guessed {len(done)} of {len(sample)}")
            time.sleep(6)
    return done


def report(everything, sample, done):
    s = sample[sample.index.isin(list(done))]
    if s.empty:
        return
    preds = {
        "Our model": s["mid"],
        "Creator's recent median": s["base"],
        "Creator's recent average": np.log1p(s["recent_mean"]),
        "Language model guess": np.log1p(pd.Series(done).loc[s.index]),
    }
    miss = pd.DataFrame({name: (s["log_views"] - p).abs() for name, p in preds.items()})
    print(f"\nSame {len(s)} videos from {s.creator.nunique()} creators ({MODEL})")
    print("Typical error (lower is better):")
    for name in miss:
        print(f"  {name:26s}{np.exp(miss[name].median()):.3f}x")

    ours, llm = miss["Our model"], miss["Language model guess"]
    print(f"\nOur model was closer on {(ours < llm).sum()} videos, "
          f"the language model on {(llm < ours).sum()}, equal on {(ours == llm).sum()}.")

    # How much could luck change this? Re-draw whole creators many times.
    rng = np.random.default_rng(0)
    groups = [g.index.to_numpy() for _, g in s.groupby("creator")]
    gaps = []
    for _ in range(2000):
        ids = np.concatenate([groups[i] for i in rng.integers(0, len(groups), len(groups))])
        gaps.append(np.exp(llm.loc[ids].median()) - np.exp(ours.loc[ids].median()))
    low, high = np.percentile(gaps, [2.5, 97.5])
    print(f"Language model error minus our error: 95% range {low:+.2f} to {high:+.2f}")
    print("Our model is clearly better." if low > 0 else
          "The language model is clearly better." if high < 0 else
          "No clear difference. Report it that way.")
    if len(s) < len(sample):
        print("\nNot finished yet. Run again before using these numbers.")


if __name__ == "__main__":
    everything, sample = load_sample()
    report(everything, sample, collect(sample))
