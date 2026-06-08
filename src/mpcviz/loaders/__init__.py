"""Log loaders for MPCViz."""

from __future__ import annotations

from pathlib import Path

from mpcviz.loaders.csv import load_csv
from mpcviz.loaders.jsonl import load_jsonl
from mpcviz.loaders.npz import load_npz
from mpcviz.schema import LogValidationError, RunLog

__all__ = ["load_run", "load_jsonl", "load_csv", "load_npz"]


def load_run(path: str | Path) -> RunLog:
    candidate = Path(path)
    suffix = candidate.suffix.lower()
    if suffix == ".jsonl":
        return load_jsonl(candidate)
    if suffix == ".csv":
        return load_csv(candidate)
    if suffix == ".npz":
        return load_npz(candidate)
    raise LogValidationError(f"{candidate}: unsupported log format; use .jsonl, .csv, or .npz")
