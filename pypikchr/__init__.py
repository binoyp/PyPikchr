"""Pythonic bindings for Pikchr — render PIC-style diagrams to SVG.

Quick start::

    import pypikchr

    result = pypikchr.render('''
        box "Hello"
        arrow
        circle "World"
    ''')
    print(result.svg)              # SVG text
    print(result.width, result.height)

    # Errors are raised as PikchrError
    try:
        pypikchr.render("@@@ bogus @@@")
    except pypikchr.PikchrError as e:
        print(e.message)           # plaintext message
        print(e.html_message)      # HTML-formatted message

    # Jupyter: a RenderResult renders itself as SVG via _repr_svg_.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Union

from . import _pikchr_ext as _ext
from ._pikchr_ext import PikchrError, RenderResult

__all__ = [
    "PikchrError",
    "RenderResult",
    "render",
    "render_to_file",
    "pikchr_version",
    "__version__",
]

__version__ = "1.0.0"

PathLike = Union[str, os.PathLike[str]]


# Attach Jupyter-friendly rich-display hooks to the C++ RenderResult class. We
# do this in Python rather than C++ to keep the binding minimal and so that
# users importing this module pick up the integration automatically.
def _repr_svg_(self: RenderResult) -> str:  # type: ignore[no-untyped-def]
    return self.svg


def _repr_html_(self: RenderResult) -> str:  # type: ignore[no-untyped-def]
    # Wrap the SVG in a div so notebooks can style it; the raw SVG also works
    # standalone, but _repr_svg_ above is the preferred path.
    return f'<div class="pypikchr-diagram">{self.svg}</div>'


RenderResult._repr_svg_ = _repr_svg_  # type: ignore[attr-defined]
RenderResult._repr_html_ = _repr_html_  # type: ignore[attr-defined]


def render(
    source: str,
    *,
    css_class: str | None = None,
    dark_mode: bool = False,
) -> RenderResult:
    """Render a Pikchr source string to SVG.

    Parameters
    ----------
    source:
        The Pikchr source text.
    css_class:
        If given, added as ``class="..."`` to the root ``<svg>`` element.
    dark_mode:
        Invert colors for dark backgrounds.

    Returns
    -------
    RenderResult
        Holds ``.svg`` (str), ``.width`` and ``.height`` (int).

    Raises
    ------
    PikchrError
        If the source fails to parse or render. The exception exposes
        ``.message`` (plaintext) and ``.html_message`` (HTML).
    """
    if not isinstance(source, str):
        raise TypeError(f"source must be str, got {type(source).__name__}")
    return _ext.render(source, css_class=css_class, dark_mode=dark_mode)


def render_to_file(
    source: str,
    path: PathLike,
    *,
    css_class: str | None = None,
    dark_mode: bool = False,
    encoding: str = "utf-8",
) -> RenderResult:
    """Render ``source`` and write the SVG to ``path``.

    Returns the :class:`RenderResult` for further inspection.
    """
    result = render(source, css_class=css_class, dark_mode=dark_mode)
    Path(path).write_text(result.svg, encoding=encoding)
    return result


def pikchr_version() -> str:
    """Return the version string of the underlying pikchr C library."""
    return _ext.version()
