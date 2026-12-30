import numpy as np
import pandas as pd
import lightgbm as lgb
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD

# Reuse the data preparation from train.py
exec(open("train.py").read().split("# Older = train")[0])

def past(keys, window):
    return df.groupby(keys)["log_views"].transform(
        lambda s: s.shift(1).rolling(window, min_periods=1).median()) - df["base"]

df["last_video"] = past(["creator", "is_short"], 1)
df["momentum"] = past(["creator", "is_short"], 3)
df["long_term"] = past(["creator", "is_short"], 30)
df["topic_history"] = past(["creator", "is_short", "skin_topic"], 10)
new = ["last_video", "momentum", "long_term", "topic_history"]
# train.py now adds these itself, so start again from the old clues only
features = [f for f in features if f not in new and not f.startswith("word")]

# Choose using the MIDDLE period only, never the newest test videos
a, b = df["published"].quantile([0.70, 0.85])
is_train = df["published"] <= a
is_valid = (df["published"] > a) & (df["published"] <= b)

tfidf = TfidfVectorizer(max_features=2000).fit(df.loc[is_train, "title"])
svd = TruncatedSVD(10, random_state=1).fit(tfidf.transform(df.loc[is_train, "title"]))
words = [f"word{i}" for i in range(10)]
df[words] = svd.transform(tfidf.transform(df["title"]))

valid = df[is_valid]
def error(change):
    return round(np.exp(np.median(np.abs(valid["target"] - change))), 3)

print("Recent median:", error(0))
for name, cols in [("Old clues", features),
                   ("+ history", features + new),
                   ("+ history + words", features + new + words)]:
    params = {"objective": "quantile", "alpha": 0.5, "learning_rate": 0.02,
              "num_leaves": 15, "min_data_in_leaf": 80, "seed": 1, "verbosity": -1}
    model = lgb.train(params, lgb.Dataset(df.loc[is_train, cols], df.loc[is_train, "target"]), 400)
    print(f"{name}:", error(model.predict(valid[cols])))