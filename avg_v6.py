import numpy as np

source = open("train_v6.py", encoding="utf-8").read().split("model = CatBoostRegressor(")[0]
first, rest = source.split("df = df[df.history_count >= 3]")
exec(first)
df["avg10"] = df.groupby(["creator", "short_type"])["views"].transform(
    lambda s: s.shift(1).rolling(10, min_periods=1).mean())
exec("df = df[df.history_count >= 3]" + rest)

err = np.abs(y[b:] - np.log1p(df.avg10.to_numpy()[b:]))
print("Test videos:", len(err))
print(f"Recent average: mean {np.exp(err.mean()):.4f}x  median {np.exp(np.median(err)):.4f}x")