from pydantic import BaseModel, Field, ConfigDict, model_validator
from typing import Literal 
from .textnorm import normalize_text
import re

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
    @model_validator(mode="after")
    def validate_answer(self):
        correct = [
            normalize_text(self.correct_answer),
            *(normalize_text(alias) for alias in self.correct_aliases)
        ]

        wrong = [
            normalize_text(self.wrong_answer),
            *(normalize_text(alias) for alias in self.wrong_aliases)
        ]

        for correct_text in correct:
            for wrong_text in wrong:
                if (
                    correct_text == wrong_text
                    or re.search(rf"\b{re.escape(wrong_text)}\b", correct_text)
                    or re.search(rf"\b{re.escape(correct_text)}\b", wrong_text)
                ):
                    raise ValueError(
                        f"Overlapping answers: '{correct_text}' and '{wrong_text}'"
                    )
        return self