"""Embedded Pikchr language reference and curated examples.

Kept as a separate module so it can be reused by both MCP tools (returning
strings) and MCP resources (exposed under pikchr:// URIs).
"""

from __future__ import annotations

REFERENCE = r"""# Pikchr language reference (concise)

Pikchr is a PIC-like language for diagrams that renders to SVG.

## File structure
- One statement per line, or separated by `;`.
- `#` starts a line comment.
- Strings: `"text"`. Adjacent strings stack vertically: `"line 1" "line 2"`.
- Backslash at end of line continues a statement onto the next line.

## Built-in object types
- `box ["label"]` — rectangle
- `circle ["label"]`
- `ellipse ["label"]`
- `oval ["label"]` — pill shape (rounded rectangle, width > height by default)
- `cylinder ["label"]`
- `file ["label"]` — document icon
- `dot` — small filled circle
- `line` — straight line; multi-segment with `then`
- `arrow` — line with arrowhead
- `spline` — smooth curve through control points
- `arc` — circular arc
- `move` — invisible motion (advances cursor without drawing)
- `text "label"` — bare text; or `"label"` as the first token

There is no built-in diamond, parallelogram, or hexagon — build them
from a `line ... then ... close` polygon.

## Object attributes (in any order, after the object type)
- `"label"` — repeatable; each becomes a stacked line of text
- `above` / `below` / `ljust` / `rjust` / `aligned` — text placement
- `color COLOR` / `fill COLOR` — stroke / fill (CSS name, #rrggbb, or rgb(R,G,B))
- `thickness DIM` / `thin` / `thick`
- `dashed [DIM]` / `dotted [DIM]`
- `invisible` — draw nothing (still occupies space)
- `behind OBJECT` — z-order below another object
- `rad DIM` — corner radius (`box rad 10px`) or curvature
- `radius DIM` / `diameter DIM` — for circle, arc
- `width DIM` / `height DIM` (aliases: `wid`, `ht`)
- `chop` — clip ends where they meet neighbors (auto for arrows)
- `<-` / `->` / `<->` — arrowhead direction on lines

## Direction and motion (for line / arrow / move / spline)
- `right [DIM]`, `left [DIM]`, `up [DIM]`, `down [DIM]`
- `then right ... then up ...` — multi-segment paths
- `from PLACE` — start point
- `to PLACE` — end point
- `go DIM heading DEG` — polar segment
- `close` — close the path back to its start

## Placement
- `at PLACE` — center at place
- `with .NORTH at PLACE` — anchor a named compass point at a place
- Place expressions:
    - `DIM right of OBJ` / `DIM above OBJ` etc.
    - `between A and B`
    - `OBJ.n` (.s/.e/.w/.ne/.nw/.se/.sw/.c/.center/.start/.end/.top/.bot/.left/.right)
    - `Nth vertex of OBJ` (for spline/line)
- `same as OBJ` — copy size of another object

## Object references
- `last` / `previous` — last drawn object
- `last TYPE` — last drawn of a specific type, e.g. `last box`
- `first` / `first TYPE`
- `Nth TYPE` — `2nd box`, `3rd circle`
- `LABEL:` — give a name; refer to it by `LABEL` later (e.g. `A.n`)

## Variables and expressions
- Variables start with `$` or are bare identifiers in uppercase:
  `$w = 1.2in`, `boxwid = 0.8in`
- Numeric expressions: `+ - * /`, parentheses, built-ins
  `abs`, `cos`, `sin`, `sqrt`, `min`, `max`, `int`
- Common defaults (overridable): `boxwid`, `boxht`, `circlerad`, `linewid`,
  `linewd`, `arrowwid`, `arrowht`, `ellipsewid`, `ellipseht`, `movewid`.

## Units
- `in` (inches, default), `cm`, `mm`, `pt`, `pc`, `px`, `%`

## Colors
- CSS color names (`red`, `cornflowerblue`, ...)
- `#rrggbb`
- `rgb(R, G, B)` with 0–255 components
- `none` / `off` — transparent

## Blocks
`[ ... ]` groups statements into a single composite object. Inside the
block, layout restarts; the block can be positioned and named as a unit:

    Group: [
      box "A"
      arrow
      box "B"
    ] with .nw at 0,0

## Macros
    define rect_label { box "$1" rad 5px width $2 }
    rect_label("hello", 1in)

## Direction context (global)
The current default direction is set by a bare `right`, `left`, `up`, or
`down` statement. New objects advance in that direction.

## Minimal first diagram

    right
    box "Start"
    arrow
    box "Middle"
    arrow
    box "End"
"""


EXAMPLES: dict[str, dict[str, str]] = {
    "hello": {
        "description": "Smallest possible diagram — a labelled box.",
        "source": 'box "Hello, world!"\n',
    },
    "flow_horizontal": {
        "description": "Three boxes connected by arrows, left to right.",
        "source": (
            "right\n"
            'box "Read"\n'
            "arrow\n"
            'box "Transform"\n'
            "arrow\n"
            'box "Write"\n'
        ),
    },
    "flow_vertical": {
        "description": "Top-down flow with rounded boxes.",
        "source": (
            "down\n"
            'box rad 8px "Start"\n'
            "arrow\n"
            'box rad 8px "Process"\n'
            "arrow\n"
            'box rad 8px "End"\n'
        ),
    },
    "labels_and_naming": {
        "description": "Named objects referenced later for non-linear connections.",
        "source": (
            "right\n"
            'A: box "A"\n'
            "move\n"
            'B: box "B"\n'
            "move\n"
            'C: box "C"\n'
            "arrow from A.e to B.w\n"
            "arrow from B.e to C.w\n"
            "arrow from A.s down 0.4in then right until even with C.s then up to C.s\n"
        ),
    },
    "decision_polygon": {
        "description": "Diamond decision node built as a 4-vertex closed line.",
        "source": (
            "right\n"
            'box "Start"; arrow\n'
            "D: line go 0.4in heading 45 \\\n"
            "       then 0.4in heading 135 \\\n"
            "       then 0.4in heading 225 \\\n"
            "       then 0.4in heading 315 close\n"
            '"Decision?" at D.c\n'
            'arrow from D.e "yes" above; box "Do it"\n'
            'arrow from D.s "no" rjust down; box "Skip"\n'
        ),
    },
    "shapes_gallery": {
        "description": "Common shapes laid out in a row.",
        "source": (
            'box "box"\n'
            'circle "circle" at 1.4in right of previous\n'
            'ellipse "ellipse" at 1.4in right of previous\n'
            'oval "oval" at 1.4in right of previous\n'
            'cylinder "cylinder" at 1.4in right of previous\n'
            'file "file" at 1.4in right of previous\n'
        ),
    },
    "colors_and_fills": {
        "description": "Stroke and fill colors.",
        "source": (
            'box "alert" color red fill "#ffeeee"\n'
            "move\n"
            'box "ok" color "#2a7" fill "#eaffea"\n'
            "move\n"
            'circle "info" color steelblue fill aliceblue\n'
        ),
    },
    "swimlane": {
        "description": "Two-lane swimlane with handoff arrows.",
        "source": (
            "$lanew = 2.6in\n"
            "$laneh = 1.6in\n"
            "L1: box width $lanew height $laneh "
            '"" "User"\n'
            "L2: box width $lanew height $laneh "
            '"" "System" at L1.e + (0.3in, 0)\n'
            'U: circle "click" at L1.n - (0, 0.5in)\n'
            'S: box "handle" at L2.n - (0, 0.5in)\n'
            "arrow from U.e to S.w\n"
            "arrow from S.s down 0.4in then left to L1.s\n"
        ),
    },
}


def get_example(name: str) -> dict[str, str]:
    """Return the example with the given name, or raise KeyError."""
    if name not in EXAMPLES:
        raise KeyError(f"unknown example: {name!r}")
    return {"name": name, **EXAMPLES[name]}


def example_index() -> list[dict[str, str]]:
    """A list of {name, description} entries for all examples."""
    return [
        {"name": name, "description": data["description"]}
        for name, data in EXAMPLES.items()
    ]
