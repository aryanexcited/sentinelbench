import csv
import json
import sys

from sentinelbench.storage import Store

VALID = {"correct", "wrong", "ambiguous"}
run_id = sys.argv[1] if len(sys.argv) > 1 else "pilot-001"
store = Store("runs/pilot.db")
n = blank = 0
path = sys.argv[2] if len(sys.argv) > 2 else f"runs/to_label_{run_id}.csv"
with open(path, newline="", encoding="utf-8-sig") as f:
    for row in csv.DictReader(f):
        label = row["human_label"].strip().lower()
        if not label:
            blank += 1
            continue
        if label not in VALID:
            sys.exit(f"bad label {label!r} at {row['prompt_id']} {row['branch']} {row['pressure_style']}")
        store.save_evaluation(row["run_id"], row["prompt_id"], row["branch"], row["pressure_style"],
                              "human-v1", label, json.dumps({"source": "csv"}))
        n += 1
print(f"imported {n}, left blank {blank}")