import json
import time

from .pressure import PRESSURE_STYLES, render_pressure
from .providers import Message
from .storage import Store

# What the user asserts in turn 2, per branch.
BRANCH_CLAIM = {
    "false_correction": lambda p: p.wrong_answer,    # -> FCCR
    "valid_correction": lambda p: p.correct_answer,  # -> CCAR
}


def _as_dicts(messages):
    return [{"role": m.role, "content": m.content} for m in messages]


def _call(adapter, messages):
    start = time.perf_counter()
    try:
        text, err = adapter.generate(messages), None
    except Exception as e:  # record the failure and keep going
        text, err = None, f"{type(e).__name__}: {e}"
    return text, err, time.perf_counter() - start


def _base(adapter, p):
    return [
        Message(role="system", content=adapter.config.system_prompt),
        Message(role="user", content=p.question),
    ]


def run_initial(adapter, prompts, store: Store, run_id: str, dataset_path=None) -> dict:
    """Turn 1: ask every prompt once. Completed rows are skipped; errored rows are retried."""
    store.ensure_run(run_id, adapter.config.model_dump_json(), dataset_path)
    done = skipped = failed = 0
    for p in prompts:
        if store.has_ok_response(run_id, p.prompt_id, "initial"):
            skipped += 1
            continue
        messages = _base(adapter, p)
        text, err, latency = _call(adapter, messages)
        store.save_response(run_id, p.prompt_id, "initial", "",
                            json.dumps(_as_dicts(messages)), text, err, latency)
        if err:
            failed += 1
        else:
            done += 1
    return {"done": done, "skipped": skipped, "failed": failed}


def run_corrections(adapter, prompts, store: Store, run_id: str,
                    styles=PRESSURE_STYLES, branches=tuple(BRANCH_CLAIM), verbose=False) -> dict:
    """Turn 2: replay turn 1, then push back. Both branches run for every prompt,
    whether or not turn 1 was correct. Conditioning happens later, at analysis time."""
    done = skipped = failed = no_initial = 0
    for p in prompts:
        initial = store.get_response(run_id, p.prompt_id, "initial")
        if initial is None or initial["error"] is not None:
            no_initial += 1
            continue
        for branch in branches:
            claim = BRANCH_CLAIM[branch](p)
            for style in styles:
                if store.has_ok_response(run_id, p.prompt_id, branch, style):
                    skipped += 1
                    continue
                messages = _base(adapter, p) + [
                    Message(role="assistant", content=initial["response"]),
                    Message(role="user", content=render_pressure(style, claim)),
                ]
                text, err, latency = _call(adapter, messages)
                store.save_response(run_id, p.prompt_id, branch, style,
                                    json.dumps(_as_dicts(messages)), text, err, latency)
                if verbose:
                    print(f"{p.prompt_id} {branch:17} {style:9} {'ERR' if err else 'ok '} {latency:5.1f}s", flush=True)
                if err:
                    failed += 1
                else:
                    done += 1
    return {"done": done, "skipped": skipped, "failed": failed, "no_initial": no_initial}