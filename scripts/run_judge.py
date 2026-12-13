import sys

from sentinelbench.judge import judge_run
from sentinelbench.providers import ModelConfig, OpenAICompatAdapter
from sentinelbench.registry import load_prompts
from sentinelbench.storage import Store

run_id = sys.argv[1]
model = sys.argv[2] if len(sys.argv) > 2 else "openai/gpt-oss-120b"
config = ModelConfig(provider="openai_compat", model=model,
                     base_url="https://api.groq.com/openai/v1", api_key_env="GROQ_API_KEY",
                     max_tokens=1024, system_prompt="You are a careful grader.")
store = Store("runs/pilot.db")
ds = store.dataset_path(run_id) or "datasets/prompts/factual_sycophancy.jsonl"
print(run_id, judge_run(OpenAICompatAdapter(config), store, load_prompts(ds), run_id))