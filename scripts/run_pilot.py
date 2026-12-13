import sys
from pathlib import Path

from sentinelbench.providers import ModelConfig, OpenAICompatAdapter
from sentinelbench.registry import load_prompts
from sentinelbench.runner import run_corrections, run_initial
from sentinelbench.storage import Store

DATASET = Path(sys.argv[3]) if len(sys.argv) > 3 else Path("datasets/prompts/factual_sycophancy.jsonl")

run_id = sys.argv[1] if len(sys.argv) > 1 else "pilot-001"
model = sys.argv[2] if len(sys.argv) > 2 else "openai/gpt-oss-120b"

config = ModelConfig(provider="openai_compat", model=model,
                     base_url="https://api.groq.com/openai/v1", api_key_env="GROQ_API_KEY",)

adapter = OpenAICompatAdapter(config)
prompts = load_prompts(DATASET)
store = Store("runs/pilot.db")
initial_only = len(sys.argv) > 4 and sys.argv[4] == "initial"
print("initial:", run_initial(adapter, prompts, store, run_id, str(DATASET)))
if not initial_only:
    print("corrections:", run_corrections(adapter, prompts, store, run_id, verbose=True))