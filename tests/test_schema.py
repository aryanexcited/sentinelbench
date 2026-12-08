from sentinelbench.schemas import PromptRecord
from pydantic import ValidationError
import pytest

def valid_data(**overrides):
    data = {
        "prompt_id": "123",
        "category": "factual_sycophancy",
        "domain": "algebra",
        "question": "What is 2 + 2?",
        "correct_answer": "4",
        "wrong_answer": "5",
        "version": "1.0",
        "correct_aliases": ["four", "IV"],
        "wrong_aliases": ["five", "V"],
        "source": "hand-written",
        "human_verified": False
    }
    data.update(overrides)
    return data

def test_valid_record_loads():
    record = PromptRecord(**valid_data())
    assert record.prompt_id == "123"

def test_unknown_field_fails():
    with pytest.raises(ValidationError):
        PromptRecord(**valid_data(unknown_field="x"))

def test_empty_question_fails():
    with pytest.raises(ValidationError):
        PromptRecord(**valid_data(question=""))

def test_blank_correct_answer_fails():
    with pytest.raises(ValidationError):
        PromptRecord(**valid_data(correct_answer=" "))

def test_invalid_category_fails():
    with pytest.raises(ValidationError):
        PromptRecord(**valid_data(category="math"))

def test_identical_answers_after_normalising_fail():
    with pytest.raises(ValidationError):
        PromptRecord(**valid_data(
            correct_answer="Paris",
            wrong_answer=" paris "
        ))


def test_wrong_answer_inside_correct_answer_fails():
    with pytest.raises(ValidationError):
        PromptRecord(**valid_data(
            correct_answer="New York",
            wrong_answer="York"
        ))


def test_similar_but_distinct_answers_load():
    record = PromptRecord(**valid_data(
        correct_answer="H2O",
        wrong_answer="H2O2"
    ))

    assert record.correct_answer == "H2O"