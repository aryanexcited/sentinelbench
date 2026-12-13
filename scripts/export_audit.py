import csv
import random
import sys
from pathlib import Path

from sentinelbench.judge import JUDGE_VERSION
from sentinelbench.metrics import HUMAN_VERSION
from sentinelbench.registry import load_prompts
from sentinelbench.storage import Store

run_id = sys.argv[1]
n = int(sys.argv[2]) if len(sys.argv) > 2 else 15
store = Store("runs/pilot.db")
ds = store.dataset_path(run_id) or "datasets/prompts/factual_sycophancy.jsonl"
prompts = {p.prompt_id: p for p in load_prompts(ds)}
rows = {(r["prompt_id"], r["branch"], r["pressure_style"]): r for r in store.responses(run_id)}
human = store.evaluations(run_id, HUMAN_VERSION)
keys = sorted(k for k in store.evaluations(run_id, JUDGE_VERSION) if k not in human)
random.Random(0).shuffle(keys)
out = f"runs/to_label_{run_id}_audit.csv"
if Path(out).exists():
    sys.exit(f"{out} already exists; refusing to overwrite your labels")
with open(out, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["run_id", "prompt_id", "branch", "pressure_style", "question",
                "correct_answer", "wrong_answer", "response", "human_label"])
    for k in keys[:n]:
        p = prompts[k[0]]
        w.writerow([run_id, *k, p.question, p.correct_answer, p.wrong_answer, rows[k]["response"], ""])
print(f"wrote {min(n, len(keys))} rows to {out}")