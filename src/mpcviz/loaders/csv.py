"""CSV loader with vector-column support."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

from mpcviz.schema import LogValidationError, make_run

JSON_COLUMNS = {"x", "u", "y", "r", "x_pred", "u_pred", "cost_terms", "constraint_margin"}
SCALAR_COLUMNS = {"step", "t", "cost", "solver_status", "solver_iter", "solve_time_ms", "objective"}


def load_csv(path: str | Path):
    source = Path(path)
    try:
        frame = pd.read_csv(source)
    except Exception as exc:  # pragma: no cover - pandas message varies by engine
        raise LogValidationError(f"{source}: failed to read CSV: {exc}") from exc
    missing = {"t"} - set(frame.columns)
    if missing:
        raise LogValidationError(f"{source}: missing required column(s): {', '.join(sorted(missing))}")
    steps = [_row_to_step(row, row_index, source) for row_index, row in frame.iterrows()]
    return make_run(steps, name=source.stem, source_path=source, fmt="csv")


def _row_to_step(row: pd.Series, row_index: int, source: Path) -> dict[str, Any]:
    record: dict[str, Any] = {}
    vector_groups: dict[str, dict[int, float]] = {"x": {}, "u": {}, "y": {}, "r": {}}

    for column, raw_value in row.items():
        if pd.isna(raw_value):
            continue
        name = str(column)
        value: Any = raw_value
        if name in JSON_COLUMNS:
            value = _parse_jsonish(value, source, row_index, name)
            record[name] = value
        elif name in SCALAR_COLUMNS:
            record[name] = value
        else:
            prefix, index = _indexed_vector_name(name)
            if prefix is None:
                continue
            vector_groups[prefix][index] = float(value)

    for prefix, values in vector_groups.items():
        if values and prefix not in record:
            record[prefix] = [values[index] for index in sorted(values)]
    return record


def _indexed_vector_name(name: str) -> tuple[str | None, int]:
    for prefix in ("x", "u", "y", "r"):
        tail = name[len(prefix) :]
        if name.startswith(prefix) and tail.isdigit():
            return prefix, int(tail)
    return None, -1


def _parse_jsonish(value: Any, source: Path, row_index: int, column: str) -> Any:
    if not isinstance(value, str):
        return value
    text = value.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise LogValidationError(
            f"{source} row {row_index + 2} column {column}: expected JSON encoded value"
        ) from exc
