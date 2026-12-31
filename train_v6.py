import os
import json
import numpy as np
import pandas as pd
from catboost import CatBoostRegressor

DATA = "videos_all.csv"
OUT = "models_v6"
os.makedirs(OUT, exist_ok=True)
df = pd.read_csv(DATA)
required = ["video_id","creator","category","title","published","collected_at","views","duration"]
missing = set(required) - set(df.columns)
if missing:
    raise ValueError(f"Missing columns: {missing}")
for c in ["published","collected_at"]:
    df[c] = pd.to_datetime(df[c], utc=True, errors="coerce", format="mixed")
df["views"] = pd.to_numeric(df.views, errors="coerce")
df["seconds"] = pd.to_timedelta(df.duration, errors="coerce").dt.total_seconds()
df = df.dropna(subset=["published","collected_at","views","seconds","creator","category"])
df = df[(df.views >= 0) & (df.seconds >= 0) & ((df.collected_at-df.published).dt.total_seconds() >= 30*86400)].copy()
df["title"] = df.title.fillna("").astype(str)
df["creator"] = df.creator.astype(str)
df["category"] = df.category.astype(str)
df["short_type"] = (df.seconds <= 60).astype(int).astype(str)
df = df.sort_values(["published","video_id"]).reset_index(drop=True)
df["log_views"] = np.log1p(df.views)
# Retrospective snapshot features: views may not have been available
# when a later video was published.
g = df.groupby(["creator","short_type"], sort=False)["log_views"]
df["history_count"] = g.cumcount()
for n in [5,10,20]:
    df[f"median_{n}"] = g.transform(lambda s: s.shift(1).rolling(n, min_periods=1).median())
    df[f"mean_{n}"] = g.transform(lambda s: s.shift(1).rolling(n, min_periods=1).mean())
df["last"] = g.shift(1)
df["std_10"] = g.transform(lambda s: s.shift(1).rolling(10,min_periods=2).std())
df["trend"] = df["median_5"] - df["median_20"]
df = df[df.history_count >= 3].copy().reset_index(drop=True)
df["hour"] = df.published.dt.hour
df["weekday"] = df.published.dt.dayofweek
df["month"] = df.published.dt.month
df["title_length"] = df.title.str.len()
df["title_words"] = df.title.str.split().str.len()
df["title_digits"] = df.title.str.count(r"\d")
df["title_exclaim"] = df.title.str.count("!")
df["title_question"] = df.title.str.count(r"\?")
df["title_caps"] = df.title.map(lambda s: sum(c.isupper() for c in s))
df["title_hashtag"] = df.title.str.count("#")
df["title_shorts"] = df.title.str.lower().str.contains("shorts", regex=False).astype(int)
df["log_seconds"] = np.log1p(df.seconds)
cats = ["creator","category","short_type"]
features = cats + ["history_count","median_5","median_10","median_20","mean_5","mean_10","mean_20","last","std_10","trend","hour","weekday","month","title_length","title_words","title_digits","title_exclaim","title_question","title_caps","title_hashtag","title_shorts","log_seconds"]
X = df[features].copy()
X[cats] = X[cats].fillna("").astype(str)
y = df.log_views.to_numpy()
base = df.median_10.to_numpy()
n = len(df)
a,b = int(n*.70),int(n*.85)
if a < 100 or b <= a or b >= n:
    raise ValueError("Not enough data")
print(f"Rows {n}; train {a}; validation {b-a}; test {n-b}", flush=True)
model = CatBoostRegressor(iterations=700, depth=5, learning_rate=.035,
    loss_function="MAE", random_seed=42, verbose=100, thread_count=4,
    allow_writing_files=False)
print("Training residual correction model...", flush=True)
model.fit(X.iloc[:a], y[:a]-base[:a], cat_features=cats,
          eval_set=(X.iloc[a:b],y[a:b]-base[a:b]),
          early_stopping_rounds=70, use_best_model=True)
model.save_model(os.path.join(OUT,"correction.cbm"))
val_corr = model.predict(X.iloc[a:b])
test_corr = model.predict(X.iloc[b:])
weights = [0., .1, .25, .5, .75, 1.]
def choose(yy, bb, cc):
    return min(weights, key=lambda w: (np.median(np.abs(yy-(bb+w*cc))), w))
global_w = choose(y[a:b],base[a:b],val_corr)
valcat = df.category.iloc[a:b].to_numpy()
cat_w = {}
for cat in np.unique(valcat):
    mask = valcat == cat
    cat_w[cat] = float(choose(y[a:b][mask],base[a:b][mask],val_corr[mask])) if mask.sum() >= 100 else float(global_w)
with open(os.path.join(OUT,"gate.json"),"w") as f:
    json.dump({"global_weight":float(global_w),"category_weights":cat_w,"features":features,"categorical":cats},f,indent=2)
testcat = df.category.iloc[b:].to_numpy()
gate = np.array([cat_w.get(c,global_w) for c in testcat])
preds = {"baseline":base[b:], "full_correction":base[b:]+test_corr,
         "global_gate":base[b:]+global_w*test_corr,
         "category_gate":base[b:]+gate*test_corr}
def metrics(actual,pred):
    err = np.abs(actual-pred)
    return float(np.exp(err.mean())),float(np.exp(np.median(err)))
print("\nValidation weights:",global_w,cat_w)
print("\nTEST RESULTS (lower is better)")
rows = []
for name,pred in preds.items():
    mean,med = metrics(y[b:],pred)
    rows.append({"model":name,"mean_error_x":mean,"median_error_x":med})
    print(f"{name:18s} mean {mean:.4f}x  median {med:.4f}x")
for cat in np.unique(testcat):
    mask = testcat == cat
    print(f"\n{cat} ({mask.sum()} videos)")
    for name,pred in preds.items():
        mean,med = metrics(y[b:][mask],pred[mask])
        print(f"  {name:18s} mean {mean:.4f}x  median {med:.4f}x")
pd.DataFrame(rows).to_csv(os.path.join(OUT,"results.csv"),index=False)
out = df.iloc[b:][["video_id","category","creator","views"]].copy()
out["actual_log"] = y[b:]
for name,pred in preds.items():
    out[name+"_log"] = pred
out["gate_weight"] = gate
out.to_csv(os.path.join(OUT,"test_predictions.csv"),index=False)
print("\nSaved to",OUT)
