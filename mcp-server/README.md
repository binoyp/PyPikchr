# pypikchr-mcp

A [Model Context Protocol](https://modelcontextprotocol.io) server that
gives LLM agents everything they need to design and render
[Pikchr](https://pikchr.org) diagrams: language reference, curated
examples, syntax validation, and the actual rendering endpoint.

Built on top of [`pypikchr`](../) — the nanobind binding for the Pikchr
C library.

## What the agent sees

### Tools

| Name                       | Purpose                                                                  |
| -------------------------- | ------------------------------------------------------------------------ |
| `render_pikchr_diagram`    | **The rendering endpoint.** Source → SVG (+ width/height). Optional file write. |
| `validate_pikchr_syntax`   | Fast yes/no parse check. Returns plaintext error on failure.             |
| `get_pikchr_reference`     | Concise language cheat sheet — objects, attributes, placement, etc.      |
| `list_pikchr_examples`     | Index of curated examples with one-line descriptions.                    |
| `get_pikchr_example`       | Full source of a named example.                                          |
| `pikchr_library_version`   | Version of the bound pikchr C library and the pypikchr Python package.   |

### Resources

The same docs are also exposed as MCP resources under the `pikchr://`
scheme, for clients that prefer resource browsing:

- `pikchr://reference`
- `pikchr://examples`
- `pikchr://examples/{name}`

## Install

The MCP server depends on a working `pypikchr` install. Build and
install `pypikchr` first (see the [top-level README](../README.md)),
then install this subproject:

```bash
# from this folder
pip install .
```

That gives you a `pypikchr-mcp` console script and a runnable module
(`python -m pypikchr_mcp`).

## Run

### Stdio (Claude Desktop, most MCP clients)

```bash
pypikchr-mcp
# equivalent:
python -m pypikchr_mcp
```

### Other transports

```bash
pypikchr-mcp --transport sse
pypikchr-mcp --transport streamable-http
```

## Register with Claude Desktop

Add to `claude_desktop_config.json` (location depends on platform —
see Claude Desktop docs):

```json
{
  "mcpServers": {
    "pypikchr": {
      "command": "pypikchr-mcp"
    }
  }
}
```

If the `pypikchr-mcp` script isn't on Claude Desktop's `PATH`, use the
absolute path to your Python and module instead:

```json
{
  "mcpServers": {
    "pypikchr": {
      "command": "C:\\Python\\Python313\\python.exe",
      "args": ["-m", "pypikchr_mcp"]
    }
  }
}
```

## A typical agent loop

```text
1. get_pikchr_reference()             ← read the cheat sheet
2. list_pikchr_examples()             ← browse curated examples
3. get_pikchr_example("flow_vertical")
4. validate_pikchr_syntax(draft)      ← iterate until ok
5. render_pikchr_diagram(final, output_path="diagram.svg")
```

## Smoke test

```bash
python -c "from pypikchr_mcp.server import render_pikchr_diagram; \
  r = render_pikchr_diagram('box \"hello\"'); \
  print('ok' if r['svg'].startswith('<svg') else 'fail', r['width'], r['height'])"
```

## License

0BSD, matching upstream Pikchr.
