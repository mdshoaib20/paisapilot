"""Builds the 4-category app data from the SAVED V6 model. No retraining.
Writes only into app_v6/."""
import os
import json
import shutil
import numpy as np
import pandas as pd
from catboost import CatBoostRegressor

# rebuild V6's features and split exactly (everything before model training)
source = open("train_v6.py", encoding="utf-8").read()
exec(source.split("model = CatBoostRegressor(")[0])

model = CatBoostRegressor()
model.load_model("models_v6/correction.cbm")
gate = json.load(open("models_v6/gate.json"))
weight = df.category.map(gate["category_weights"]).fillna(gate["global_weight"]).to_numpy()
mid = base + weight * model.predict(X)

# 80% range: how far off V6 was on the validation videos, per category
residual = y - mid
low, high = mid.copy(), mid.copy()
print("\n80% range check on test videos")
for cat in sorted(df.category.unique()):
    m = df.category.to_numpy() == cat
    q10, q90 = np.quantile(residual[a:b][m[a:b]], [.1, .9])
    low[m], high[m] = mid[m] + q10, mid[m] + q90
    test = np.where(m)[0]
    test = test[test >= b]
    inside = np.mean((y[test] >= low[test]) & (y[test] <= high[test]))
    print(f"  {cat:10s} {inside:.1%} inside ({len(test)} videos)")

# anonymous creator numbers, the same in both files
raw = pd.read_csv("videos_all.csv")
names = {c: f"Creator_{i}" for i, c in enumerate(raw.creator.astype(str).drop_duplicates(), 1)}
os.makedirs("app_v6", exist_ok=True)

t = df.iloc[b:][["creator", "published", "title", "category", "short_type",
                 "subscribers_now", "views"]].copy()
t["low"], t["mid"], t["high"], t["base"] = low[b:], mid[b:], high[b:], base[b:]
t["creator"] = t.creator.map(names)
t.to_csv("app_v6/test_predictions.csv", index=False)

v = raw[["creator", "published", "title", "views", "likes", "category"]].copy()
v["creator"] = v.creator.astype(str).map(names)
v.to_csv("app_v6/videos.csv", index=False)

# picks by views per rupee against most-followed, one random test video per creator
def views_of(sample, column, budget):
    spent = total = 0
    for r in sample.sort_values(column, ascending=False).itertuples():
        if r.price <= .2 * budget and spent + r.price <= budget:
            spent += r.price
            total += r.views
    return total

t["price"] = (t.subscribers_now * .10).clip(5000, 200000)  # SIMULATED
t["score"] = np.expm1(t.low.clip(lower=0)) / t.price
print("\nOur picks vs most-followed, 200 draws (simulated prices)")
for cat, part in t.groupby("category"):
    for budget in [600000, 1000000]:
        wins = losses = 0
        for seed in range(200):
            sample = part.groupby("creator").sample(1, random_state=seed)
            ours = views_of(sample, "score", budget)
            famous = views_of(sample, "subscribers_now", budget)
            wins += ours > famous
            losses += ours < famous
        print(f"  {cat:10s} {budget:>9,}: wins {wins}, losses {losses}, ties {200 - wins - losses}")

for name in ["ai.py", "requirements.txt"]:
    if os.path.exists(name):
        shutil.copy(name, "app_v6/" + name)
print("\nSaved app data to app_v6/")
