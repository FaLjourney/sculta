#!/usr/bin/env python3
"""Fail when the MCP tools/list payload exceeds its o200k token ceiling.

Usage: check_mcp_tokens.py BINARY MAX_TOKENS
Requires the `tiktoken` package.
"""

import json
import subprocess
import sys


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    binary, limit_text = argv
    try:
        limit = int(limit_text)
    except ValueError:
        print(f"invalid token limit: {limit_text!r}", file=sys.stderr)
        return 2
    try:
        import tiktoken
    except ImportError:
        print("tiktoken is required: pip install tiktoken", file=sys.stderr)
        return 2

    request = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list"}) + "\n"
    proc = subprocess.run(
        [binary, "--root", "."],
        input=request,
        text=True,
        capture_output=True,
        timeout=30,
        check=False,
    )
    if proc.returncode != 0:
        print(f"{binary} exited {proc.returncode}: {proc.stderr.strip()}", file=sys.stderr)
        return 1
    try:
        tools = json.loads(proc.stdout)["result"]["tools"]
    except (json.JSONDecodeError, KeyError, TypeError) as exc:
        print(f"cannot read tools/list response: {exc}", file=sys.stderr)
        return 1

    payload = json.dumps(tools, separators=(",", ":"))
    tokens = len(tiktoken.get_encoding("o200k_base").encode(payload))
    status = "OK" if tokens <= limit else "OVER"
    print(f"{status} MCP tools/list: {tokens} o200k tokens (budget {limit})")
    return 0 if tokens <= limit else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
