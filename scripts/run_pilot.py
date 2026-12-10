import sys
from pathlib import Path

from sentinelbench.providers import ModelConfig, OpenAICompatAdapter  # copy the config values from your smoke test
from sentinelbench.registry import load_prompts
from sentinelbench.runner import run_corrections, run_initial
from sentinelbench.storage import Store

DATASET = Path("datasets/prompts/factual_sycophancy.jsonl")
config = ModelConfig(provider="openai_compat", model="openai/gpt-oss-120b",
                     base_url="https://api.groq.com/openai/v1", api_key_env="GROQ_API_KEY")

run_id = sys.argv[1] if len(sys.argv) > 1 else "pilot-001"
adapter = OpenAICompatAdapter(config)
prompts = load_prompts(DATASET)
store = Store("runs/pilot.db")
print("initial:", run_initial(adapter, prompts, store, run_id, str(DATASET)))
print("corrections:", run_corrections(adapter, prompts, store, run_id))