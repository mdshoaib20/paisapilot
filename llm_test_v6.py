"""Fair test for V6: a language model guesses views, compared on the SAME test videos.
Run it from the main project folder. If it stops, run it again and it continues."""
import json
import os
import time

import numpy as np
import pandas as pd
import requests

MODEL = "gemini-3.1-flash-lite"
PER_CREATOR = 2      # up to 2 random test videos for each creator
BATCH = 20           # videos in one request
SAVE = "llm_guesses_v6.csv"
REPORTED = (2.563, 1.953)   # V6 mean and median error written in the report

PROMPT = """You forecast YouTube views. For each video you get its category, title, length, upload
time and the creator's earlier typical (median) and average views. Guess how many views the video
had about a month or more after upload. Use your own judgement.
Reply with JSON only: a list like [{"id": 0, "views": 1000}], one entry for every id.
Videos:
"""


def load_data():
    # same data preparation as train_v6.py, so the history numbers match
    code = open("train_v6.py", encoding="utf-8").read().split("df = df[df.history_count >= 3]")[0]
    ns = {}
    exec(code, ns)
    df = ns["df"]
    df["recent_mean"] = df.groupby(["creator", "short_type"], sort=False)["views"].transform(
        lambda s: s.shift(1).rolling(10, min_periods=1).mean())
    pred = pd.read_csv("models_v6/test_predictions.csv")
    info = df[["video_id", "title", "seconds", "published", "median_10", "recent_mean"]]
    t = pred.merge(info.drop_duplicates("video_id"), on="video_id", how="left", validate="one_to_one")
    if t.median_10.isna().any() or not np.allclose(t.median_10, t.baseline_log):
        raise SystemExit("videos_all.csv does not match the saved predictions. Stop and send this message.")
    return t


def errors(actual, pred):
    miss = np.abs(actual - pred)
    return float(np.exp(miss.mean())), float(np.exp(np.median(miss)))


def v6_column(t):
    """The saved column that matches the V6 numbers in the report."""
    names = ["full_correction_log", "global_gate_log", "category_gate_log"]
    gap = {n: np.abs(np.subtract(errors(t.actual_log, t[n]), REPORTED)).sum() for n in names}
    best = min(names, key=gap.get)
    mean, median = errors(t.actual_log, t[best])
    print(f"V6 column used: {best}, all {len(t)} test videos: mean {mean:.3f}x, median {median:.3f}x")
    if gap[best] > 0.01:
        print("WARNING: this does not match the report numbers. Send this output.")
    return best


def describe(i, r):
    # only things known before upload
    return {"id": int(i), "category": r.category, "title": str(r.title), "seconds": int(r.seconds),
            "uploaded": str(r.published)[:16],
            "creator_recent_median_views": int(round(np.expm1(r.median_10))),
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
    done = {}
    if os.path.exists(SAVE):
        saved = dict(pd.read_csv(SAVE)[["video_id", "guess"]].values)
        done = {i: saved[v] for i, v in sample.video_id.items() if v in saved}
    key = open("gemini_key.txt", encoding="utf-8-sig").read().strip()
    todo = sample[~sample.index.isin(list(done))]
    for start in range(0, len(todo), BATCH):
        found = ask(todo.iloc[start:start + BATCH], key)
        if found is None:
            print("Stopped. Run the script again later; finished guesses are saved.")
            break
        done.update(found)
        pd.DataFrame({"video_id": sample.video_id.loc[list(done)], "guess": list(done.values())}
                     ).to_csv(SAVE, index=False)
        print(f"Guessed {len(done)} of {len(sample)}")
        time.sleep(6)
    return done


def report(sample, done, column):
    s = sample[sample.index.isin(list(done))]
    if s.empty:
        return
    preds = {"V6 model": s[column], "Creator's recent median": s.baseline_log,
             "Creator's recent average": np.log1p(s.recent_mean),
             "Language model guess": np.log1p(pd.Series(done).loc[s.index])}
    print(f"\nSame {len(s)} videos from {s.creator.nunique()} creators ({MODEL})")
    print(f"{'Typical error (lower is better)':34s}{'mean':>9s}{'median':>9s}")
    for name, p in preds.items():
        mean, median = errors(s.actual_log, p)
        print(f"  {name:32s}{mean:8.3f}x{median:8.3f}x")

    ours = (s.actual_log - preds["V6 model"]).abs()
    llm = (s.actual_log - preds["Language model guess"]).abs()
    print(f"\nV6 was closer on {(ours < llm).sum()} videos, the language model on "
          f"{(llm < ours).sum()}, equal on {(ours == llm).sum()}.")

    # how much could luck change this? re-draw whole creators many times
    rng = np.random.default_rng(0)
    groups = [g.index.to_numpy() for _, g in s.groupby("creator")]
    gaps = []
    for _ in range(2000):
        ids = np.concatenate([groups[i] for i in rng.integers(0, len(groups), len(groups))])
        gaps.append(np.exp(llm.loc[ids].median()) - np.exp(ours.loc[ids].median()))
    low, high = np.percentile(gaps, [2.5, 97.5])
    print(f"Median error, language model minus V6: 95% range {low:+.2f} to {high:+.2f}")
    print("V6 is clearly better." if low > 0 else
          "The language model is clearly better." if high < 0 else
          "No clear difference. Report it that way.")
    if len(s) < len(sample):
        print("\nNot finished yet. Run again before using these numbers.")


if __name__ == "__main__":
    t = load_data()
    column = v6_column(t)
    sample = t.sample(frac=1, random_state=7)
    sample = sample[sample.groupby("creator").cumcount() < PER_CREATOR]
    report(sample, collect(sample), column)
