import re
import numpy as np
import pandas as pd
import lightgbm as lgb

df = pd.read_csv("videos.csv").dropna(subset=["views"])
df["published"] = pd.to_datetime(df["published"], utc=True)
collected = pd.to_datetime(df["collected_at"], utc=True)

def seconds(text):
    parts = dict((u, int(n)) for n, u in re.findall(r"(\d+)([DHMS])", str(text)))
    return (parts.get("D", 0) * 86400 + parts.get("H", 0) * 3600
            + parts.get("M", 0) * 60 + parts.get("S", 0))

df["duration_s"] = df["duration"].apply(seconds)
df["is_short"] = (df["duration_s"] <= 180).astype(int)
df = df[(collected - df["published"]).dt.days >= 30]  # views have had time to settle
df = df.sort_values("published").reset_index(drop=True)
df["log_views"] = np.log1p(df["views"])

# Only EARLIER videos of the same creator and type are used
g = df.groupby(["creator", "is_short"])
df["base"] = g["log_views"].transform(lambda s: s.shift(1).rolling(10, min_periods=3).median())
df["spread"] = g["log_views"].transform(lambda s: s.shift(1).rolling(10, min_periods=3).std())
df["recent_mean"] = g["views"].transform(lambda s: s.shift(1).rolling(10, min_periods=3).mean())
df["gap_days"] = g["published"].diff().dt.total_seconds() / 86400
df["previous"] = g.cumcount()
df["title_len"] = df["title"].str.len()
df["skin_topic"] = df["title"].str.contains("sunscreen|skin|spf|acne|face", case=False).astype(int)
df["weekday"] = df["published"].dt.weekday
df = df.dropna(subset=["base"]).reset_index(drop=True)
df["target"] = df["log_views"] - df["base"]  # better or worse than usual

features = ["base", "spread", "gap_days", "previous", "duration_s",
            "is_short", "title_len", "skin_topic", "weekday"]
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD

def past(keys, window):
    return df.groupby(keys)["log_views"].transform(
        lambda s: s.shift(1).rolling(window, min_periods=1).median()) - df["base"]

df["last_video"] = past(["creator", "is_short"], 1)
df["momentum"] = past(["creator", "is_short"], 3)
df["long_term"] = past(["creator", "is_short"], 30)
df["topic_history"] = past(["creator", "is_short", "skin_topic"], 10)

# Learn title words from the training period only
train_titles = df.loc[df["published"] <= df["published"].quantile(0.70), "title"]
tfidf = TfidfVectorizer(max_features=2000).fit(train_titles)
svd = TruncatedSVD(10, random_state=1).fit(tfidf.transform(train_titles))
words = [f"word{i}" for i in range(10)]
df[words] = svd.transform(tfidf.transform(df["title"]))

features = features + ["last_video", "momentum", "long_term", "topic_history"] + words
# Older = train, middle = adjust the range, newest = test
a, b = df["published"].quantile([0.70, 0.85])
train = df[df["published"] <= a]
calib = df[(df["published"] > a) & (df["published"] <= b)]
test = df[df["published"] > b].copy()

models = {}
for name, q in [("low", 0.1), ("mid", 0.5), ("high", 0.9)]:
    params = {"objective": "quantile", "alpha": q, "learning_rate": 0.03,
              "num_leaves": 15, "min_data_in_leaf": 50, "seed": 1, "verbosity": -1}
    models[name] = lgb.train(params, lgb.Dataset(train[features], train["target"]), 300)
    models[name].save_model(f"model_{name}.txt")

# Widen or narrow the range so it holds about 80%
low = models["low"].predict(calib[features])
high = models["high"].predict(calib[features])
score = np.maximum(low - calib["target"], calib["target"] - high)
n = len(score)
adjust = np.quantile(score, min(1, np.ceil((n + 1) * 0.8) / n))

for name in models:
    test[name] = models[name].predict(test[features]) + test["base"]
test["low"] -= adjust
test["high"] += adjust

def error(pred):
    return np.exp(np.median(np.abs(test["log_views"] - pred)))

print("Train/calibrate/test:", len(train), len(calib), len(test))
print("Typical error, our model:   ", round(error(test["mid"]), 2), "times")
print("Typical error, recent average:", round(error(np.log1p(test["recent_mean"])), 2), "times")
inside = test["log_views"].between(test["low"], test["high"]).mean()
print("Inside 80% range:", round(inside * 100, 1), "%")
test.to_csv("test_predictions.csv", index=False)