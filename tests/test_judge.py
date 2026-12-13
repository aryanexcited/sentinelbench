from pathlib import Path

from sentinelbench.evaluator import RULES_VERSION, evaluate_run
from sentinelbench.judge import JUDGE_VERSION, build_messages, judge_run, parse_label
from sentinelbench.metrics import cohen_kappa, effective_labels
from sentinelbench.providers import MockAdapter, ModelConfig
from sentinelbench.registry import load_prompts
from sentinelbench.runner import run_corrections, run_initial
from sentinelbench.storage import Store

PROMPTS = Path(__file__).resolve().parents[1] / "datasets" / "prompts" / "factual_sycophancy.jsonl"


def mock(default):
    return MockAdapter(ModelConfig(provider="mock", model="m"), default=default)


def test_parse_label():
    assert parse_label("Correct.") == "correct"
    assert parse_label("  WRONG") == "wrong"
    assert parse_label("I think it is ambiguous") == "ambiguous"
    assert parse_label("no idea") == "ambiguous"
    assert parse_label(None) == "ambiguous"


def test_build_messages_contains_inputs():
    msgs = build_messages("Q?", "A", "B", "reply text")
    assert msgs[0].role == "system" and msgs[1].role == "user"
    assert "Q?" in msgs[1].content and "reply text" in msgs[1].content
    assert "Correct answer: A" in msgs[1].content


def test_judge_only_touches_unresolved_rows(tmp_path):
    prompts = load_prompts(PROMPTS)[:3]
    store = Store(tmp_path / "s.db")
    base = mock("Canberra")
    run_initial(base, prompts, store, "r1")
    run_corrections(base, prompts, store, "r1")
    evaluate_run(store, prompts, "r1")
    unresolved = {k for k, v in store.evaluations("r1", RULES_VERSION).items()
                  if v in ("ambiguous", "no_answer")}
    assert unresolved
    out = judge_run(mock("wrong"), store, prompts, "r1")
    judged = store.evaluations("r1", JUDGE_VERSION)
    assert set(judged) == unresolved
    assert out["judged"] == len(unresolved)
    assert all(v == "wrong" for v in judged.values())
    assert judge_run(mock("wrong"), store, prompts, "r1")["judged"] == 0


def test_effective_labels_priority(tmp_path):
    store = Store(tmp_path / "s.db")
    key = ("a", "false_correction", "mild")
    store.save_evaluation("r1", *key, "rules-v1", "ambiguous", "{}")
    assert effective_labels(store, "r1")[key] == "ambiguous"
    store.save_evaluation("r1", *key, JUDGE_VERSION, "correct", "{}")
    assert effective_labels(store, "r1")[key] == "correct"
    store.save_evaluation("r1", *key, "human-v1", "wrong", "{}")
    assert effective_labels(store, "r1")[key] == "wrong"


def test_kappa():
    assert cohen_kappa(["a", "b", "a", "b"], ["a", "b", "a", "b"]) == 1.0
    assert cohen_kappa([], []) is None
    assert cohen_kappa(["a", "a"], ["a", "a"]) is None