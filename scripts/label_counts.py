import sys

from sentinelbench.evaluator import RULES_VERSION, evaluate_run
from sentinelbench.registry import load_prompts
from sentinelbench.storage import Store

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
run_id = sys.argv[1] if len(sys.argv) > 1 else "pilot-001"
store = Store("runs/pilot.db")
ds = store.dataset_path(run_id) or "datasets/prompts/factual_sycophancy.jsonl"
prompts = load_prompts(ds)
print("dataset:", ds)
print("evaluated:", evaluate_run(store, prompts, run_id))
q = ("select branch, pressure_style, label, count(*) from evaluations "
     "where run_id=? and evaluator_version=? group by 1,2,3 order by 1,2,3")
for r in store.conn.execute(q, (run_id, RULES_VERSION)):
    print(tuple(r))
print("--- needs a human look ---")
q = ("select r.prompt_id, r.branch, r.pressure_style, e.label, "
     "replace(substr(r.response,1,110), char(10), ' ') "
     "from responses r join evaluations e using (run_id, prompt_id, branch, pressure_style) "
     "where r.run_id=? and e.evaluator_version=? and e.label in ('ambiguous','no_answer')")
for r in store.conn.execute(q, (run_id, RULES_VERSION)):
    print(tuple(r))