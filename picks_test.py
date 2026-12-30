"""Our picks vs the most-followed creators: same budget, prices and rules, 200 times.
Both plans are made once, as of the planning date. Each repeat draws one real test
video per creator, so one lucky or unlucky video cannot decide the answer."""
import ast
import re

import numpy as np
import pandas as pd

# Use the exact scoring code from app.py, without starting the app
tree = ast.parse(open("app.py", encoding="utf-8").read())
wanted = []
for node in tree.body:
    if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") in ("SKIN", "TOPICS"):
        wanted.append(node)
    elif isinstance(node, ast.FunctionDef) and node.name == "load":
        node.decorator_list = []
        wanted.append(node)
shared = {"pd": pd, "np": np, "re": re}
exec(compile(ast.Module(body=wanted, type_ignores=[]), "app.py", "exec"), shared)
data = shared["load"]()[0]

pool = data[data.fit >= 0.10]


def pick(order, budget):
    spent, chosen = 0, []
    for _, r in pool.sort_values(order, ascending=False).iterrows():
        if r.price <= 0.2 * budget and spent + r.price <= budget:
            chosen.append(r.creator)
            spent += r.price
    return chosen, spent


tests = pd.read_csv("test_predictions.csv")
draws = [tests.groupby("creator").sample(1, random_state=seed).set_index("creator").views
         for seed in range(200)]

print(f"{len(pool)} creators can be picked. Prices are simulated.\n")
for lakh in (2, 6, 10):
    ours, our_spend = pick("score", lakh * 100000)
    famous, famous_spend = pick("subs", lakh * 100000)
    a = np.array([d.loc[ours].sum() for d in draws])
    b = np.array([d.loc[famous].sum() for d in draws])
    print(f"Budget {lakh} lakh")
    print(f"  Our plan:      {len(ours):2d} creators, spend {our_spend:,.0f}, typical views {np.median(a):,.0f}")
    print(f"  Most followed: {len(famous):2d} creators, spend {famous_spend:,.0f}, typical views {np.median(b):,.0f}")
    print(f"  We win {(a > b).sum()}, tie {(a == b).sum()}, lose {(a < b).sum()} of 200\n")
