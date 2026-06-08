"""JSON Lines loader."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from mpcviz.schema import LogValidationError, make_run


def load_jsonl(path: str | Path):
    source = Path(path)
    metadata: dict[str, Any] = {}
    steps: list[dict[str, Any]] = []
    with source.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            text = line.strip()
            if not text:
                continue
            try:
                record = json.loads(text)
            except json.JSONDecodeError as exc:
                raise LogValidationError(f"{source} line {line_number}: invalid JSON") from exc
            if not isinstance(record, dict):
                raise LogValidationError(f"{source} line {line_number}: expected a JSON object")
            if "metadata" in record and len(record) == 1:
                metadata.update(record["metadata"] or {})
                continue
            steps.append(record)
    return make_run(steps, name=source.stem, source_path=source, fmt="jsonl", metadata=metadata)
