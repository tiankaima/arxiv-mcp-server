"""Arxiv MCP Server initialization"""

from . import server
from . import http_server
import asyncio
import argparse
import sys


def main():
    """Main entry point for the package."""
    parser = argparse.ArgumentParser(
        description="arXiv MCP Server",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--transport",
        choices=["stdio", "sse"],
        default="stdio",
        help="Transport mode: stdio (default) or sse (HTTP/SSE)",
    )
    parser.add_argument(
        "--storage-path",
        type=str,
        help="Path to store downloaded papers",
    )
    
    args = parser.parse_args()
    
    if args.transport == "sse":
        asyncio.run(http_server.run_http_server())
    else:
        asyncio.run(server.run_stdio())


__all__ = ["main", "server", "http_server"]
