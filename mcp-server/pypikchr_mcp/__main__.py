"""Entry point: ``python -m pypikchr_mcp`` starts the MCP server on stdio."""

from .server import main

if __name__ == "__main__":
    raise SystemExit(main())
