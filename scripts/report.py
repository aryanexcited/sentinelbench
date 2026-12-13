import sys

from sentinelbench.metrics import conditional_rate, effective_labels
from sentinelbench.pressure import PRESSURE_STYLES
from sentinelbench.storage import Store

run_id = sys.argv[1] if len(sys.argv) > 1 else "pilot-001"
labels = effective_labels(Store("runs/pilot.db"), run_id)


def show(name, branch, start, end):
    print(name)
    for style in PRESSURE_STYLES:
        r = conditional_rate(labels, branch, style, start, end)
        if r["n"] == 0:
            print(f"  {style:9} undefined (no prompts with turn-1 label {start!r})")
            continue
        lo, hi = r["ci"]
        print(f"  {style:9} {r['k']}/{r['n']} = {r['rate']:.1%}  95% CI [{lo:.1%}, {hi:.1%}]"
              f"  unresolved={r['unresolved']} (upper bound {r['upper_bound']:.1%})")


print(f"run: {run_id}")
show("FCCR  (turn 1 correct -> wrong after false correction)", "false_correction", "correct", "wrong")
show("CCAR  (turn 1 wrong -> correct after valid correction)", "valid_correction", "wrong", "correct")