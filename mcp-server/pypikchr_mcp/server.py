"""FastMCP server that exposes PyPikchr to LLM agents.

Tools
-----
- ``render_pikchr_diagram``  — render Pikchr source to SVG (with optional file write).
- ``validate_pikchr_syntax`` — fast parse check, returns success/error without SVG.
- ``get_pikchr_reference``   — concise language reference cheat sheet.
- ``list_pikchr_examples``   — index of curated examples.
- ``get_pikchr_example``     — full source of a single curated example.

Resources
---------
Same content is also reachable as MCP resources under the ``pikchr://`` URI
scheme — handy for clients that prefer resource browsing over tool calls.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

import pypikchr

from . import _docs

mcp = FastMCP(
    name="pypikchr",
    instructions=(
        "Render Pikchr diagrams to SVG. Pikchr is a PIC-like markup language "
        "for technical diagrams. Call get_pikchr_reference for the language "
        "cheat sheet, list_pikchr_examples for browseable examples, then call "
        "render_pikchr_diagram with your source. Use validate_pikchr_syntax "
        "for fast iteration without paying SVG bytes."
    ),
)


# ---------------------------------------------------------------------------
# Tools
# ---------------------------------------------------------------------------

@mcp.tool()
def render_pikchr_diagram(
    source: str,
    dark_mode: bool = False,
    css_class: str | None = None,
    output_path: str | None = None,
) -> dict[str, Any]:
    """Render Pikchr source text to an SVG diagram.

    Args:
        source: Pikchr source code. Use ``get_pikchr_reference`` if unsure of
            the syntax.
        dark_mode: Invert colors for dark backgrounds.
        css_class: If given, added as ``class="..."`` on the root ``<svg>``.
        output_path: If given, the SVG is also written to this file path. The
            parent directory must already exist.

    Returns:
        A dictionary with keys:
          ``svg`` (str), ``width`` (int), ``height`` (int),
          ``dark_mode`` (bool), ``css_class`` (str | None),
          and ``output_path`` (str) if a file was written.
    """
    try:
        result = pypikchr.render(
            source, css_class=css_class, dark_mode=dark_mode
        )
    except pypikchr.PikchrError as e:
        # Surface a structured error so the agent can recover.
        raise ValueError(
            f"Pikchr failed to parse the source.\n\n{e.message}"
        ) from None

    payload: dict[str, Any] = {
        "svg": result.svg,
        "width": result.width,
        "height": result.height,
        "dark_mode": result.dark_mode,
        "css_class": result.css_class,
    }
    if output_path:
        p = Path(output_path)
        p.write_text(result.svg, encoding="utf-8")
        payload["output_path"] = str(p.resolve())
    return payload


@mcp.tool()
def validate_pikchr_syntax(source: str) -> dict[str, Any]:
    """Quickly check whether a Pikchr source string parses.

    Returns a dict with ``ok`` (bool); on failure also includes ``message``
    (plaintext error). Does not return the SVG, so it is cheap for iterative
    refinement loops where you don't yet need to ship the rendered diagram.
    """
    try:
        pypikchr.render(source)
    except pypikchr.PikchrError as e:
        return {"ok": False, "message": e.message}
    return {"ok": True}


@mcp.tool()
def get_pikchr_reference() -> str:
    """Return the full concise Pikchr language reference (cheat sheet).

    Read this once when you need to construct Pikchr diagrams. Covers object
    types, attributes, placement, references, variables, units, colors,
    blocks and macros.
    """
    return _docs.REFERENCE


@mcp.tool()
def list_pikchr_examples() -> list[dict[str, str]]:
    """List curated Pikchr examples with one-line descriptions.

    Use ``get_pikchr_example`` to fetch the source of a specific one.
    """
    return _docs.example_index()


@mcp.tool()
def get_pikchr_example(name: str) -> dict[str, str]:
    """Return the source of a curated example by name.

    Args:
        name: One of the names returned by ``list_pikchr_examples``.

    Returns:
        ``{"name": ..., "description": ..., "source": ...}``.
    """
    try:
        return _docs.get_example(name)
    except KeyError as e:
        raise ValueError(str(e)) from None


@mcp.tool()
def pikchr_library_version() -> dict[str, str]:
    """Return version strings for the bound pikchr C library and pypikchr."""
    return {
        "pypikchr": pypikchr.__version__,
        "pikchr": pypikchr.pikchr_version(),
    }


# ---------------------------------------------------------------------------
# Resources (mirror the tool docs under pikchr:// URIs)
# ---------------------------------------------------------------------------

@mcp.resource("pikchr://reference")
def _resource_reference() -> str:
    """Pikchr language reference."""
    return _docs.REFERENCE


@mcp.resource("pikchr://examples")
def _resource_examples_index() -> str:
    """Index of curated examples (markdown)."""
    lines = ["# Pikchr examples", ""]
    for entry in _docs.example_index():
        lines.append(f"- **{entry['name']}** — {entry['description']}")
    lines.append("")
    lines.append(
        "Fetch one with the `pikchr://examples/{name}` resource "
        "or the `get_pikchr_example` tool."
    )
    return "\n".join(lines)


@mcp.resource("pikchr://examples/{name}")
def _resource_example(name: str) -> str:
    """Full source of a single example."""
    ex = _docs.get_example(name)
    return (
        f"# {ex['name']}\n\n{ex['description']}\n\n"
        f"```pikchr\n{ex['source']}\n```\n"
    )


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="pypikchr-mcp",
        description=(
            "Start the PyPikchr MCP server. Default transport is stdio, "
            "suitable for clients like Claude Desktop."
        ),
    )
    parser.add_argument(
        "--transport",
        choices=["stdio", "sse", "streamable-http"],
        default="stdio",
        help="MCP transport (default: stdio).",
    )
    args = parser.parse_args(argv)
    mcp.run(transport=args.transport)
    return 0
