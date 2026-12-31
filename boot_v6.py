import numpy as np
import pandas as pd

d = pd.read_csv("models_v6/test_predictions.csv")
new = np.abs(d.actual_log - d.category_gate_log).to_numpy()
old = np.abs(d.actual_log - d.baseline_log).to_numpy()
rows = [np.where(d.creator == c)[0] for c in d.creator.unique()]
rng = np.random.default_rng(42)

diffs = []
for _ in range(2000):
    i = np.concatenate([rows[k] for k in rng.integers(0, len(rows), len(rows))])
    diffs.append((np.exp(np.median(new[i])) - np.exp(np.median(old[i])),
                  np.exp(new[i].mean()) - np.exp(old[i].mean())))

low, high = np.percentile(diffs, [2.5, 97.5], axis=0)
print("V6 minus baseline (negative = V6 better)")
print(f"median: {low[0]:+.4f} to {high[0]:+.4f}")
print(f"mean:   {low[1]:+.4f} to {high[1]:+.4f}")