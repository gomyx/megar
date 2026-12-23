#!/usr/bin/env python3
"""megar: Reports packages in a pip requirements file that are not pinned to one exact version.

Usage: python3 main.py [--json] [--quiet] [--max N] FILE [FILE ...]
Exit status: 0 nothing found, 1 findings, 2 a file could not be read.
MIT License. See LICENSE.
"""
import argparse
import json
import os
import sys

import re

NAME = re.compile(r"[<>=!~;\[ ]")


def check(text, base="."):
    """Return (line, message) for requirements that are not pinned with ==."""
    out = []
    for n, raw in enumerate(text.splitlines(), 1):
        s = raw.split(" #", 1)[0].strip()
        if not s or s.startswith(("#", "-")) or " @ " in s:
            continue
        spec = s.split(";", 1)[0]
        name = NAME.split(spec, maxsplit=1)[0]
        if "==" in spec:
            continue
        if any(op in spec for op in (">=", "<=", "~=", "!=", "<", ">")):
            out.append((n, f"{name} has a range but no exact pin (use ==)"))
        else:
            out.append((n, f"{name} is not pinned"))
    return out



def main(argv=None):
    ap = argparse.ArgumentParser(prog="megar", description="Reports packages in a pip requirements file that are not pinned to one exact version.")
    ap.add_argument("files", nargs="+", help="files to check ('-' reads standard input)")
    ap.add_argument("--json", action="store_true", help="print one JSON object per finding")
    ap.add_argument("--quiet", action="store_true", help="print nothing; only set the exit status")
    ap.add_argument("--max", type=int, default=0, metavar="N", help="stop after N findings (0 = no limit)")
    args = ap.parse_args(argv)
    total = 0
    for path in args.files:
        try:
            text = sys.stdin.read() if path == "-" else open(path, encoding="utf-8").read()
        except (OSError, UnicodeDecodeError) as e:
            print(f"megar: {path}: {e}", file=sys.stderr)
            return 2
        base = "." if path == "-" else os.path.dirname(path) or "."
        for line, message in sorted(check(text, base)):
            total += 1
            if not args.quiet:
                if args.json:
                    print(json.dumps({"file": path, "line": line, "message": message}))
                else:
                    print(f"{path}:{line}: {message}")
            if args.max and total >= args.max:
                return 1
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
