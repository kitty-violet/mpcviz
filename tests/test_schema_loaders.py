from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from mpcviz.loaders import load_csv, load_jsonl, load_npz, load_run
from mpcviz.schema import LogValidationError, StepLog, make_run


def _steps():
    return [
        {
            "t": 0.0,
            "x": [1.0, 0.0],
            "u": [0.1],
            "r": [0.0, 0.0],
            "x_pred": [[1.0, 0.0], [0.9, -0.1]],
            "u_pred": [[0.1], [0.08]],
            "constraint_margin": [0.2, 0.1],
            "cost": 1.0,
            "cost_terms": {"tracking": 0.9, "effort": 0.1},
            "solver_status": "solved",
            "solver_iter": 8,
            "solve_time_ms": 1.4,
            "objective": 1.1,
        },
        {
            "t": 0.1,
            "x": [0.9, -0.1],
            "u": [0.08],
            "r": [0.0, 0.0],
            "constraint_margin": [-0.03, 0.2],
            "cost": 0.8,
            "solver_status": "max_iter",
            "solver_iter": 30,
            "solve_time_ms": 2.3,
        },
    ]


def test_make_run_validates_dimensions():
    run = make_run(_steps(), name="sample")

    assert run.n_steps == 2
    assert run.x_dim == 2
    assert run.u_dim == 1
    assert isinstance(run.steps[0], StepLog)


def test_jsonl_loader_reports_bad_line(tmp_path: Path):
    path = tmp_path / "bad.jsonl"
    path.write_text(json.dumps({"t": 0.0, "x": [1.0]}) + "\n", encoding="utf-8")

    with pytest.raises(LogValidationError, match="step/line 1"):
        load_jsonl(path)


def test_load_jsonl(tmp_path: Path):
    path = tmp_path / "run.jsonl"
    with path.open("w", encoding="utf-8") as handle:
        handle.write(json.dumps({"metadata": {"case": "unit"}}) + "\n")
        for row in _steps():
            handle.write(json.dumps(row) + "\n")

    run = load_run(path)

    assert run.format == "jsonl"
    assert run.metadata["case"] == "unit"
    assert run.steps[1].solver_status == "max_iter"


def test_load_csv_with_indexed_and_json_columns(tmp_path: Path):
    path = tmp_path / "run.csv"
    pd.DataFrame(
        [
            {
                "t": 0.0,
                "x0": 1.0,
                "x1": 0.0,
                "u0": 0.1,
                "r0": 0.0,
                "r1": 0.0,
                "x_pred": json.dumps([[1.0, 0.0], [0.9, -0.1]]),
                "constraint_margin": json.dumps([0.2, 0.1]),
            },
            {
                "t": 0.1,
                "x0": 0.9,
                "x1": -0.1,
                "u0": 0.08,
                "constraint_margin": json.dumps([-0.03, 0.2]),
            },
        ]
    ).to_csv(path, index=False)

    run = load_csv(path)

    assert run.format == "csv"
    assert run.x_dim == 2
    assert run.steps[0].x_pred == [[1.0, 0.0], [0.9, -0.1]]


def test_load_npz(tmp_path: Path):
    path = tmp_path / "run.npz"
    np.savez(
        path,
        t=np.array([0.0, 0.1]),
        x=np.array([[1.0, 0.0], [0.9, -0.1]]),
        u=np.array([[0.1], [0.08]]),
        constraint_margin=np.array([[0.2, 0.1], [-0.03, 0.2]]),
        solver_status=np.array(["solved", "max_iter"]),
    )

    run = load_npz(path)

    assert run.format == "npz"
    assert run.steps[1].constraint_margin == [-0.03, 0.2]
    assert run.steps[1].solver_status == "max_iter"


def test_load_npz_rejects_object_arrays(tmp_path: Path):
    path = tmp_path / "unsafe.npz"
    np.savez(
        path,
        t=np.array([0.0]),
        x=np.array([[{"state": 1.0}]], dtype=object),
        u=np.array([[0.1]]),
    )

    with pytest.raises(LogValidationError, match="object/pickle array"):
        load_npz(path)


def test_load_npz_rejects_cost_terms_mapping_channel(tmp_path: Path):
    path = tmp_path / "cost_terms.npz"
    np.savez(
        path,
        t=np.array([0.0]),
        x=np.array([[1.0]]),
        u=np.array([[0.1]]),
        cost_terms=np.array(['{"tracking": 1.0}']),
    )

    with pytest.raises(LogValidationError, match="NPZ cost_terms is not supported"):
        load_npz(path)
