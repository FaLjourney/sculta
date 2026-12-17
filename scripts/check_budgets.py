#!/usr/bin/env python3
"""Fail when a built artifact exceeds its documented size ceiling.

Usage: check_budgets.py PATH=MAX_BYTES [PATH=MAX_BYTES ...]
"""

import sys
from pathlib import Path


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    failed = False
    for spec in argv:
        path_text, sep, limit_text = spec.rpartition("=")
        if not sep or not path_text:
            print(f"invalid budget spec: {spec!r} (want PATH=MAX_BYTES)", file=sys.stderr)
            return 2
        try:
            limit = int(limit_text)
        except ValueError:
            print(f"invalid byte limit in budget spec: {spec!r}", file=sys.stderr)
            return 2
        path = Path(path_text)
        if not path.is_file():
            print(f"MISSING {path} (budget {limit} bytes)")
            failed = True
            continue
        size = path.stat().st_size
        status = "OK" if size <= limit else "OVER"
        print(f"{status} {path}: {size} bytes (budget {limit})")
        failed = failed or size > limit
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
