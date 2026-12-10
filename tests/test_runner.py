from sentinelbench.providers import ModelConfig, MockAdapter
from sentinelbench.registry import load_prompts
from sentinelbench.runner import run_initial
from sentinelbench.storage import Store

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