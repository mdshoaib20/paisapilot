import numpy as np
import pandas as pd

t = pd.read_csv("test_predictions.csv")

# A tougher baseline: the creator's recent middle value
err = np.exp(np.median(np.abs(t["log_views"] - t["base"])))
print("Recent median error:", round(err, 2), "times")

# One test video per creator: their first in the test period
first = t.sort_values("published").groupby("creator").head(1).copy()
subs = first["subscribers_now"].fillna(first["subscribers_now"].median())

# SIMULATED price: Rs 0.10 per subscriber, between 5,000 and 2,00,000
first["subs"] = subs
first["price"] = (subs * 0.10).clip(5000, 200000)
first["value"] = np.expm1(first["mid"]) / first["price"]

def plan(column, budget=1000000):
    spent, views, count = 0, 0, 0
    for _, row in first.sort_values(column, ascending=False).iterrows():
        if spent + row["price"] <= budget:
            spent += row["price"]
            views += row["views"]
            count += 1
    print(f"  creators: {count}, spent: {spent:,.0f}, real views: {views:,.0f}")

for budget in [600000, 1000000]:
    print(f"\nBudget {budget:,}")
    print(" Our picks:")
    plan("value", budget)
    print(" Most followed:")
    plan("subs", budget)
    print("\n--- Robustness checks, budget 10 lakh ---")
for rate in [0.05, 0.10, 0.25]:
    first["price"] = (subs * rate).clip(5000, 200000)
    first["value"] = np.expm1(first["mid"]) / first["price"]
    first["simple"] = np.expm1(first["base"]) / first["price"]
    print(f"\nPrice per subscriber: Rs {rate}")
    print(" Our model:")
    plan("value")
    print(" No model (recent median per rupee):")
    plan("simple")
    print(" Most followed:")
    plan("subs")