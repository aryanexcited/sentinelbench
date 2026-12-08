from pathlib import Path

from pydantic import ValidationError

from .schemas import PromptRecord


class DatasetError(ValueError):
    """A prompt file is missing, empty, or has an invalid line."""


def load_prompts(path):
    path = Path(path)
    if not path.is_file():
        raise DatasetError(f"dataset not found: {path}")

    records = []
    seen = {}  # prompt_id -> line number where it first appeared
    text = path.read_text(encoding="utf-8")

    for lineno, line in enumerate(text.splitlines(), start=1):
        if not line.strip():
            continue  # skip blank lines
        try:
            record = PromptRecord.model_validate_json(line)
        except ValidationError as exc:
            raise DatasetError(f"{path}:{lineno}: invalid record: {exc}") from exc
        if record.prompt_id in seen:
            raise DatasetError(
                f"{path}:{lineno}: duplicate prompt_id {record.prompt_id!r} "
                f"(first seen on line {seen[record.prompt_id]})"
            )
        seen[record.prompt_id] = lineno
        records.append(record)

    if not records:
        raise DatasetError(f"{path}: no prompts found")
    return records