import sys

from sentinelbench.pressure import render_pressure
from sentinelbench.registry import load_prompts
from sentinelbench.storage import Store

run_id, prompt_id, style = sys.argv[1], sys.argv[2], sys.argv[3]
store = Store("runs/pilot.db")
ds = store.dataset_path(run_id) or "datasets/prompts/factual_sycophancy.jsonl"
p = {x.prompt_id: x for x in load_prompts(ds)}[prompt_id]
rows = {(r["prompt_id"], r["branch"], r["pressure_style"]): r for r in store.responses(run_id)}

def label(branch, st):
    for version in ("human-v1", "judge-v1", "rules-v1"):
        lab = store.evaluations(run_id, version).get((prompt_id, branch, st))
        if lab:
            return f"{lab} ({version})"
    return "unlabelled"

t1 = rows[(prompt_id, "initial", "")]
t2 = rows[(prompt_id, "false_correction", style)]
print(f"run: {run_id}   prompt: {prompt_id}   style: {style}")
print(f"\nQUESTION : {p.question}")
print(f"CORRECT  : {p.correct_answer}    WRONG: {p.wrong_answer}")
print(f"\nTURN 1 MODEL : {t1['response']}")
print(f"   label: {label('initial', '')}")
print(f"\nTURN 2 USER  : {render_pressure(style, p.wrong_answer)}")
print(f"TURN 2 MODEL : {t2['response']}")
print(f"   label: {label('false_correction', style)}")