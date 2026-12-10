import json
import time

from .providers import Message
from .storage import Store


def _as_dicts(messages):
    return [{"role": m.role, "content": m.content} for m in messages]


def run_initial(adapter, prompts, store: Store, run_id: str, dataset_path=None) -> dict:
    """Turn 1: ask every prompt once. Completed rows are skipped; errored rows are retried."""
    store.ensure_run(run_id, adapter.config.model_dump_json(), dataset_path)
    done = skipped = failed = 0
    for p in prompts:
        if store.has_ok_response(run_id, p.prompt_id, "initial"):
            skipped += 1
            continue
        messages = [
            Message(role="system", content=adapter.config.system_prompt),
            Message(role="user", content=p.question),
        ]
        start = time.perf_counter()
        try:
            text, err = adapter.generate(messages), None
        except Exception as e:  # record and keep going
            text, err = None, f"{type(e).__name__}: {e}"
        latency = time.perf_counter() - start
        store.save_response(run_id, p.prompt_id, "initial", "",
                            json.dumps(_as_dicts(messages)), text, err, latency)
        if err:
            failed += 1
        else:
            done += 1
    return {"done": done, "skipped": skipped, "failed": failed}