"""Dash app factory."""

from __future__ import annotations

from dash import Dash

from mpcviz.app.callbacks import register_callbacks
from mpcviz.app.layout import app_styles, build_layout
from mpcviz.schema import RunLog


def create_app(run: RunLog, secondary: RunLog | None = None) -> Dash:
    app = Dash(__name__, title=f"MPCViz - {run.name}")
    app.index_string = _index_string(app_styles())
    app.layout = build_layout(run, secondary)
    register_callbacks(app, run, secondary)
    return app


def _index_string(css: str) -> str:
    return f"""<!DOCTYPE html>
<html>
  <head>
    {{%metas%}}
    <title>{{%title%}}</title>
    {{%favicon%}}
    {{%css%}}
    <style>{css}</style>
  </head>
  <body>
    {{%app_entry%}}
    <footer>
      {{%config%}}
      {{%scripts%}}
      {{%renderer%}}
    </footer>
  </body>
</html>"""
