import sys
from collections import Counter

from sentinelbench.judge import JUDGE_VERSION
from sentinelbench.metrics import HUMAN_VERSION, cohen_kappa
from sentinelbench.storage import Store

run_id = sys.argv[1]
store = Store("runs/pilot.db")
h = store.evaluations(run_id, HUMAN_VERSION)
j = store.evaluations(run_id, JUDGE_VERSION)
keys = sorted(set(h) & set(j))
a, b = [h[k] for k in keys], [j[k] for k in keys]
print(f"rows labelled by both human and judge: {len(keys)}")
if keys:
    print(f"raw agreement: {sum(x == y for x, y in zip(a, b)) / len(keys):.1%}")
    print("kappa:", cohen_kappa(a, b))
    for (x, y), c in sorted(Counter(zip(a, b)).items()):
        print(f"  human={x:9} judge={y:9} {c}")
    print("disagreements:")
    for k in keys:
        if h[k] != j[k]:
            print(" ", k, "human:", h[k], "judge:", j[k])