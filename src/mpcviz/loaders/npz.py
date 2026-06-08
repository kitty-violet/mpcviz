"""NPZ loader for array-oriented MPC logs."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np

from mpcviz.schema import LogValidationError, make_run


def load_npz(path: str | Path):
    source = Path(path)
    try:
        with np.load(source, allow_pickle=False) as archive:
            keys = set(archive.files)
            missing = {"t", "x", "u"} - keys
            if missing:
                raise LogValidationError(
                    f"{source}: missing required array(s): {', '.join(sorted(missing))}"
                )
            if "cost_terms" in keys:
                raise LogValidationError(
                    f"{source}: NPZ cost_terms is not supported because it usually requires "
                    "object/pickle arrays; use JSONL or CSV JSON fields for cost term mappings"
                )

            t_values = np.asarray(_read_array(archive, "t", source), dtype=float)
            x_values = _as_2d(_read_array(archive, "x", source), "x", source)
            u_values = _as_2d(_read_array(archive, "u", source), "u", source)
            n_steps = len(t_values)
            if x_values.shape[0] != n_steps or u_values.shape[0] != n_steps:
                raise LogValidationError(
                    f"{source}: t, x, and u must share the same first dimension"
                )

            optional = {
                key: _read_array(archive, key, source)
                for key in keys - {"t", "x", "u", "cost_terms"}
            }
    except Exception as exc:  # pragma: no cover - numpy message varies
        if isinstance(exc, LogValidationError):
            raise
        raise LogValidationError(f"{source}: failed to read NPZ: {exc}") from exc
    steps = []
    for index in range(n_steps):
        record: dict[str, Any] = {
            "step": index,
            "t": float(t_values[index]),
            "x": x_values[index].tolist(),
            "u": u_values[index].tolist(),
        }
        _copy_optional(record, optional, index, n_steps)
        steps.append(record)
    return make_run(steps, name=source.stem, source_path=source, fmt="npz")


def _read_array(archive: np.lib.npyio.NpzFile, key: str, source: Path) -> np.ndarray:
    try:
        values = archive[key]
    except ValueError as exc:
        if "Object arrays cannot be loaded" in str(exc):
            raise LogValidationError(
                f"{source}: NPZ key '{key}' uses an object/pickle array, which is not "
                "supported; use JSONL or CSV JSON fields for structured data"
            ) from exc
        raise LogValidationError(f"{source}: failed to read NPZ key '{key}': {exc}") from exc
    if values.dtype == object:
        raise LogValidationError(
            f"{source}: NPZ key '{key}' uses an object/pickle array, which is not supported"
        )
    return values


def _copy_optional(record: dict[str, Any], arrays: dict[str, Any], index: int, n_steps: int) -> None:
    for key, values in arrays.items():
        arr = np.asarray(values)
        if arr.shape == ():
            continue
        if arr.shape[0] != n_steps:
            continue
        item = arr[index]
        if key in {"solver_status"}:
            record[key] = str(item)
        else:
            record[key] = item.tolist() if hasattr(item, "tolist") else item


def _as_2d(values: Any, key: str, source: Path) -> np.ndarray:
    arr = np.asarray(values, dtype=float)
    if arr.ndim == 1:
        arr = arr.reshape(-1, 1)
    if arr.ndim != 2:
        raise LogValidationError(f"{source}: {key} must be a one- or two-dimensional array")
    return arr
