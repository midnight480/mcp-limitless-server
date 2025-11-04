"""Entry point for running the MCP server."""

import asyncio
import sys

from .server import main as server_main


def main():
    """Entry point for the command-line interface."""
    try:
        asyncio.run(server_main())
    except KeyboardInterrupt:
        sys.exit(0)


if __name__ == "__main__":
    main()

