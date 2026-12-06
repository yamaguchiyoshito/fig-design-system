"""FIG Design System: validation and semantic-preserving exports."""

from .core import FigureError, Issue, load_figure, validate_figure
from .render import render_mermaid, render_svg, render_table

VERSION = "0.1.0"
__all__ = ["VERSION", "FigureError", "Issue", "load_figure", "validate_figure",
           "render_svg", "render_mermaid", "render_table"]
