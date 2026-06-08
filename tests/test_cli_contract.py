from __future__ import annotations

import json
from pathlib import Path

from typer.testing import CliRunner

from mpcviz.cli import app

runner = CliRunner()


def test_inspect_command(tmp_path: Path):
    path = tmp_path / "run.jsonl"
    path.write_text(json.dumps({"t": 0.0, "x": [1.0], "u": [0.1]}) + "\n", encoding="utf-8")

    result = runner.invoke(app, ["inspect", str(path)])

    assert result.exit_code == 0
    assert "MPCViz run" in result.output


def test_export_report_command(tmp_path: Path):
    path = tmp_path / "run.jsonl"
    out = tmp_path / "report.md"
    path.write_text(json.dumps({"t": 0.0, "x": [1.0], "u": [0.1]}) + "\n", encoding="utf-8")

    result = runner.invoke(app, ["export-report", str(path), "--out", str(out)])

    assert result.exit_code == 0
    assert out.exists()
    assert "Report written" in result.output


def test_bad_log_returns_error(tmp_path: Path):
    path = tmp_path / "bad.jsonl"
    path.write_text(json.dumps({"t": 0.0, "x": [1.0]}) + "\n", encoding="utf-8")

    result = runner.invoke(app, ["inspect", str(path)])

    assert result.exit_code == 2
    assert "Log error" in result.output
