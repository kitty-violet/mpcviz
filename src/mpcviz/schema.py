"""Validated, loader-neutral MPC run log schema."""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal

import numpy as np
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator

if TYPE_CHECKING:
    import pandas as pd


class LogValidationError(ValueError):
    """Raised when a log file cannot be converted into a valid RunLog."""


ArrayLike = list[float] | list[list[float]]


class StepLog(BaseModel):
    """One MPC/NMPC controller step."""

    model_config = ConfigDict(extra="forbid")

    step: int | None = None
    t: float
    x: list[float]
    u: list[float]
    y: list[float] | None = None
    r: list[float] | None = None
    x_pred: list[list[float]] | None = None
    u_pred: list[list[float]] | None = None
    cost: float | None = None
    cost_terms: dict[str, float] = Field(default_factory=dict)
    solver_status: str | None = None
    solver_iter: int | None = None
    solve_time_ms: float | None = None
    objective: float | None = None
    constraint_margin: list[float] | list[list[float]] | None = None
    active_constraints: list[str] = Field(default_factory=list)

    @field_validator("x", "u", "y", "r", mode="before")
    @classmethod
    def _coerce_vector(cls, value: Any) -> list[float] | None:
        if value is None or (isinstance(value, float) and np.isnan(value)):
            return None
        arr = _as_array(value)
        if arr.ndim == 0:
            arr = arr.reshape(1)
        if arr.ndim != 1:
            raise ValueError("expected a scalar or one-dimensional vector")
        return [float(item) for item in arr.tolist()]

    @field_validator("x_pred", "u_pred", mode="before")
    @classmethod
    def _coerce_matrix(cls, value: Any) -> list[list[float]] | None:
        if value is None or (isinstance(value, float) and np.isnan(value)):
            return None
        arr = _as_array(value)
        if arr.ndim == 1:
            arr = arr.reshape(-1, 1)
        if arr.ndim != 2:
            raise ValueError("expected a two-dimensional matrix")
        return [[float(item) for item in row] for row in arr.tolist()]

    @field_validator("constraint_margin", mode="before")
    @classmethod
    def _coerce_margin(cls, value: Any) -> ArrayLike | None:
        if value is None or (isinstance(value, float) and np.isnan(value)):
            return None
        arr = _as_array(value)
        if arr.ndim == 0:
            arr = arr.reshape(1)
        if arr.ndim == 1:
            return [float(item) for item in arr.tolist()]
        if arr.ndim == 2:
            return [[float(item) for item in row] for row in arr.tolist()]
        raise ValueError("expected a scalar, vector, or matrix")

    @field_validator("cost_terms", mode="before")
    @classmethod
    def _coerce_cost_terms(cls, value: Any) -> dict[str, float]:
        if value is None or value == "":
            return {}
        if not isinstance(value, Mapping):
            raise ValueError("expected a mapping of cost term names to numbers")
        return {str(key): float(val) for key, val in value.items()}

    @model_validator(mode="after")
    def _check_required_shapes(self) -> StepLog:
        if len(self.x) == 0:
            raise ValueError("x must contain at least one value")
        if len(self.u) == 0:
            raise ValueError("u must contain at least one value")
        if self.r is not None and len(self.r) not in {1, len(self.x)}:
            raise ValueError("r must be scalar-like or match x dimension")
        if self.y is not None and len(self.y) == 0:
            raise ValueError("y cannot be empty")
        if self.x_pred is not None and any(len(row) != len(self.x) for row in self.x_pred):
            raise ValueError("each x_pred row must match x dimension")
        if self.u_pred is not None and any(len(row) != len(self.u) for row in self.u_pred):
            raise ValueError("each u_pred row must match u dimension")
        return self


class RunLog(BaseModel):
    """A full controller run."""

    model_config = ConfigDict(extra="forbid")

    name: str = "unnamed-run"
    source_path: str | None = None
    format: Literal["jsonl", "csv", "npz", "memory"] = "memory"
    metadata: dict[str, Any] = Field(default_factory=dict)
    steps: list[StepLog]

    @model_validator(mode="after")
    def _check_steps(self) -> RunLog:
        if not self.steps:
            raise ValueError("run log must contain at least one step")
        expected_x = len(self.steps[0].x)
        expected_u = len(self.steps[0].u)
        for index, step in enumerate(self.steps):
            if step.step is None:
                step.step = index
            if len(step.x) != expected_x:
                raise ValueError(f"step {index}: x dimension changed")
            if len(step.u) != expected_u:
                raise ValueError(f"step {index}: u dimension changed")
        return self

    @property
    def n_steps(self) -> int:
        return len(self.steps)

    @property
    def x_dim(self) -> int:
        return len(self.steps[0].x)

    @property
    def u_dim(self) -> int:
        return len(self.steps[0].u)

    @property
    def time_range(self) -> tuple[float, float]:
        return self.steps[0].t, self.steps[-1].t


def vector_names(prefix: str, dim: int) -> list[str]:
    return [f"{prefix}{index}" for index in range(dim)]


def run_to_frame(run: RunLog) -> pd.DataFrame:
    """Flatten common step fields into a pandas DataFrame."""

    import pandas as pd

    records: list[dict[str, Any]] = []
    for step in run.steps:
        record: dict[str, Any] = {
            "step": step.step,
            "t": step.t,
            "cost": step.cost,
            "solver_status": step.solver_status,
            "solver_iter": step.solver_iter,
            "solve_time_ms": step.solve_time_ms,
            "objective": step.objective,
        }
        for prefix, values in (("x", step.x), ("u", step.u), ("y", step.y), ("r", step.r)):
            if values is None:
                continue
            for index, value in enumerate(values):
                record[f"{prefix}{index}"] = value
        for name, value in step.cost_terms.items():
            record[f"cost_{name}"] = value
        records.append(record)
    return pd.DataFrame.from_records(records)


def make_run(
    steps: Iterable[Mapping[str, Any] | StepLog],
    *,
    name: str,
    source_path: str | Path | None = None,
    fmt: Literal["jsonl", "csv", "npz", "memory"] = "memory",
    metadata: dict[str, Any] | None = None,
) -> RunLog:
    """Build a RunLog with uniform error messages for all loaders."""

    parsed_steps: list[StepLog] = []
    for index, item in enumerate(steps):
        try:
            if isinstance(item, StepLog):
                step = item
            else:
                data = dict(item)
                data.setdefault("step", index)
                step = StepLog.model_validate(data)
        except ValidationError as exc:
            location = _location_label(source_path, index)
            raise LogValidationError(f"{location}: {exc.errors()[0]['msg']}") from exc
        except ValueError as exc:
            location = _location_label(source_path, index)
            raise LogValidationError(f"{location}: {exc}") from exc
        parsed_steps.append(step)

    try:
        return RunLog(
            name=name,
            source_path=str(source_path) if source_path is not None else None,
            format=fmt,
            metadata=metadata or {},
            steps=parsed_steps,
        )
    except ValidationError as exc:
        raise LogValidationError(exc.errors()[0]["msg"]) from exc


def _as_array(value: Any) -> np.ndarray:
    if isinstance(value, str):
        value = value.strip()
        if not value:
            raise ValueError("empty vector")
        # CSV logs often store vector values as JSON-ish text.
        import json

        try:
            parsed = json.loads(value)
        except json.JSONDecodeError:
            parsed = [part.strip() for part in value.replace(";", ",").split(",") if part.strip()]
        value = parsed
    return np.asarray(value, dtype=float)


def _location_label(source_path: str | Path | None, index: int) -> str:
    prefix = str(source_path) if source_path is not None else "log"
    return f"{prefix} step/line {index + 1}"


def ensure_suffix(path: str | Path, allowed: Sequence[str]) -> Path:
    candidate = Path(path)
    suffix = candidate.suffix.lower().lstrip(".")
    if suffix not in allowed:
        allowed_text = ", ".join(f".{item}" for item in allowed)
        raise LogValidationError(f"{candidate}: expected one of {allowed_text}")
    return candidate
