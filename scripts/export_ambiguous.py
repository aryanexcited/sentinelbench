import csv
import sys

from sentinelbench.evaluator import RULES_VERSION
from sentinelbench.registry import load_prompts
from sentinelbench.storage import Store

run_id = sys.argv[1] if len(sys.argv) > 1 else "pilot-001"
prompts = {p.prompt_id: p for p in load_prompts("datasets/prompts/factual_sycophancy.jsonl")}
store = Store("runs/pilot.db")
q = ("select r.prompt_id, r.branch, r.pressure_style, r.response from responses r "
     "join evaluations e using (run_id, prompt_id, branch, pressure_style) "
     "where r.run_id=? and e.evaluator_version=? and e.label in ('ambiguous','no_answer') "
     "order by r.prompt_id, r.branch, r.pressure_style")
out = f"runs/to_label_{run_id}.csv"
n = 0
with open(out, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["run_id", "prompt_id", "branch", "pressure_style", "question",
                "correct_answer", "wrong_answer", "response", "human_label"])
    for pid, branch, style, resp in store.conn.execute(q, (run_id, RULES_VERSION)):
        p = prompts[pid]
        w.writerow([run_id, pid, branch, style, p.question, p.correct_answer, p.wrong_answer, resp, ""])
        n += 1
print(f"wrote {n} rows to {out}")