# PyPikchr

Pythonic bindings for [Pikchr](https://pikchr.org) — a PIC-like diagram
markup language that renders to SVG. Built with **C++20** and
[**nanobind**](https://nanobind.readthedocs.io/).

```python
import pypikchr

result = pypikchr.render("""
    box "Hello"
    arrow
    circle "World"
""")

print(result.svg)              # SVG markup
print(result.width, result.height)
```

## Features

- One-call rendering: `pypikchr.render(source)` returns a `RenderResult`
  with `.svg`, `.width`, `.height`.
- Pythonic options: keyword-only `dark_mode`, `css_class`.
- Real exceptions: `PikchrError` on parse/render failure with both
  `.message` (plaintext) and `.html_message` (HTML-encoded).
- Jupyter integration: a `RenderResult` shows its SVG inline via
  `_repr_svg_` / `_repr_html_`.
- File helper: `pypikchr.render_to_file(source, "out.svg")`.
- CLI: `python -m pypikchr input.pikchr -o out.svg` or just `pypikchr`.

## API

| Symbol                       | Purpose                                                                |
| ---------------------------- | ---------------------------------------------------------------------- |
| `pypikchr.render(source, *, css_class=None, dark_mode=False)` | Render to `RenderResult`. |
| `pypikchr.render_to_file(source, path, *, css_class=None, dark_mode=False)` | Render and write SVG. |
| `pypikchr.RenderResult`      | `.svg`, `.width`, `.height`, `.dark_mode`, `.css_class`.               |
| `pypikchr.PikchrError`       | Raised on failure; has `.message` and `.html_message`.                 |
| `pypikchr.pikchr_version()`  | Version string of the embedded pikchr library.                         |
| `pypikchr.__version__`       | Version of the `pypikchr` Python package.                              |

## CLI

```text
pypikchr [INPUT] [-o OUTPUT] [--dark-mode] [--class NAME]
```

If `INPUT` is omitted or `-`, source is read from stdin. If `-o` is
omitted, SVG is written to stdout.

## Building from source

Requirements:

- Python **3.13+**
- A C/C++ compiler with C++20 support (MSVC 2022, GCC 11+, Clang 14+)
- CMake 3.20+

```bash
pip install -e .                  # editable install
# or
pip wheel .
```

The pre-generated `pikchr.c` and `pikchr.h` are vendored under `vendor/`,
so no parser-generator or version-stamper runs at build time. CMake
fetches nanobind via `FetchContent` (pinned to a tag — override with
`-DNANOBIND_GIT_TAG=...`) and compiles `vendor/pikchr.c` together with
`src/pypikchr_ext.cpp` into a single nanobind module.

The `.pyi` type stub and `py.typed` marker are emitted by
`nanobind.stubgen` against the freshly built module and installed into
the wheel automatically.

## Tests

```bash
pip install -e .[test]
pytest
```

## License

Released under 0BSD, matching upstream [Pikchr](https://pikchr.org).
The vendored `vendor/pikchr.c` retains its original Pikchr copyright
notice and blessing in-source.
