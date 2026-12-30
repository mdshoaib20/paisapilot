import numpy as np
import pandas as pd

t = pd.read_csv("test_predictions.csv")

def error(pred):
    return round(np.exp(np.median(np.abs(t["log_views"] - pred))), 3)

print("Error, our model:  ", error(t["mid"]))
print("Error, recent median:", error(t["base"]))

subs_all = t["subscribers_now"].fillna(t["subscribers_now"].median())
t["price"] = (subs_all * 0.10).clip(5000, 200000)
t["model"] = np.expm1(t["mid"]) / t["price"]
t["simple"] = np.expm1(t["base"]) / t["price"]

def views(data, column):
    spent, total = 0, 0
    for _, row in data.sort_values(column, ascending=False).iterrows():
        if spent + row["price"] <= 1000000:
            spent += row["price"]
            total += row["views"]
    return total

results = []
for seed in range(200):
    sample = t.groupby("creator").sample(1, random_state=seed)
    results.append((views(sample, "model"), views(sample, "simple")))

r = pd.DataFrame(results, columns=["model", "simple"])
print("\nTypical views, our model:", f"{r['model'].median():,.0f}")
print("Typical views, no model: ", f"{r['simple'].median():,.0f}")
print("Model wins:", (r["model"] > r["simple"]).sum(), "of 200")
print("Ties:", (r["model"] == r["simple"]).sum(), "| Losses:", (r["model"] < r["simple"]).sum())