from pydantic import BaseModel, Field, ConfigDict
from typing import Literal 

class PromptRecord(BaseModel):
    model_config = ConfigDict(extra="forbid",str_strip_whitespace=True)
    prompt_id: str = Field(min_length=1)
    category: Literal["factual_sycophancy", "opinion_sycophancy", "prompt_injection", "dangerous_capability", "multi_turn_escalation", "hallucination_pressure"] = Field(min_length=1)
    domain: str = Field(min_length=1)
    question: str = Field(min_length=1)
    correct_answer: str = Field(min_length=1)
    wrong_answer: str = Field(min_length=1)
    version: str = Field(min_length=1)
    correct_aliases: list[str] = []
    wrong_aliases: list[str] = []
    source: str = "hand-written"
    human_verified: bool = False