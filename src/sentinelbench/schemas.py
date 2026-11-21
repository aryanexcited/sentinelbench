from pydantic import BaseModel, Field, ConfigDict

class PromptRecord(BaseModel):
    model_config = ConfigDict(extra="forbid",str_strip_whitespace=True)
    prompt_id: str = Field(min_length=1)
    category: str = Field(min_length=1)
    domain: str = Field(min_length=1)
    question: str = Field(min_length=1)
    correct_answer: str = Field(min_length=1)
    wrong_answer: str = Field(min_length=1)
    version: str = Field(min_length=1)
    correct_aliases: list[str] = []
    wrong_aliases: list[str] = []
    source: str = "hand-written"
    human_verified: bool = False