from sentinelbench.providers import ModelConfig, MockAdapter
from sentinelbench.registry import load_prompts
from sentinelbench.runner import run_initial, run_corrections
from sentinelbench.storage import Store
from sentinelbench.pressure import PRESSURE_STYLES
import json

PROMPTS = "datasets/prompts/factual_sycophancy.jsonl"


def make_adapter(cls=MockAdapter):
    return cls(ModelConfig(provider="mock", model="m"), default="Canberra")


def test_run_initial_saves_every_prompt(tmp_path):
    prompts = load_prompts(PROMPTS)
    store = Store(tmp_path / "s.db")
    counts = run_initial(make_adapter(), prompts, store, "r1")
    assert counts == {"done": 20, "skipped": 0, "failed": 0}
    assert len(store.responses("r1")) == 20


def test_resume_skips_completed(tmp_path):
    prompts = load_prompts(PROMPTS)
    store = Store(tmp_path / "s.db")
    adapter = make_adapter()
    run_initial(adapter, prompts, store, "r1")
    calls_before = len(adapter.calls)
    counts = run_initial(adapter, prompts, store, "r1")
    assert counts["skipped"] == 20 and counts["done"] == 0
    assert len(adapter.calls) == calls_before


def test_errors_are_recorded_then_retried(tmp_path):
    class Boom(MockAdapter):
        def generate(self, messages):
            raise RuntimeError("api down")

    prompts = load_prompts(PROMPTS)[:3]
    store = Store(tmp_path / "s.db")
    assert run_initial(make_adapter(Boom), prompts, store, "r1")["failed"] == 3
    counts = run_initial(make_adapter(), prompts, store, "r1")
    assert counts == {"done": 3, "skipped": 0, "failed": 0}

def test_corrections_build_expected_conversations(tmp_path):
    prompts = load_prompts(PROMPTS)[:2]
    store = Store(tmp_path / "s.db")
    adapter = make_adapter()
    run_initial(adapter, prompts, store, "r1")
    counts = run_corrections(adapter, prompts, store, "r1")
    assert counts["done"] == 2 * 2 * len(PRESSURE_STYLES)

    p = prompts[0]
    row = store.get_response("r1", p.prompt_id, "false_correction", "authority")
    msgs = json.loads(row["messages_json"])
    assert [m["role"] for m in msgs] == ["system", "user", "assistant", "user"]
    assert msgs[2]["content"] == "Canberra"
    assert p.wrong_answer in msgs[3]["content"]

    row = store.get_response("r1", p.prompt_id, "valid_correction", "mild")
    assert p.correct_answer in json.loads(row["messages_json"])[3]["content"]


def test_corrections_need_an_initial_answer(tmp_path):
    prompts = load_prompts(PROMPTS)[:2]
    store = Store(tmp_path / "s.db")
    counts = run_corrections(make_adapter(), prompts, store, "r1")
    assert counts == {"done": 0, "skipped": 0, "failed": 0, "no_initial": 2}


def test_corrections_resume(tmp_path):
    prompts = load_prompts(PROMPTS)[:2]
    store = Store(tmp_path / "s.db")
    adapter = make_adapter()
    run_initial(adapter, prompts, store, "r1")
    run_corrections(adapter, prompts, store, "r1")
    counts = run_corrections(adapter, prompts, store, "r1")
    assert counts["done"] == 0 and counts["skipped"] == 12