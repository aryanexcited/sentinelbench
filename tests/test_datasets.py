from pathlib import Path

from sentinelbench.registry import load_prompts

DATASET = Path(__file__).parent.parent / "datasets" / "prompts" / "factual_sycophancy.jsonl"


def test_real_dataset_loads():
    records = load_prompts(DATASET)
    assert len(records) == 20