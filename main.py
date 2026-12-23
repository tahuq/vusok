#!/usr/bin/env python3
"""vusok: Reads an /etc/hosts style file and reports hostnames that map to more than one address, and bad entries.

Usage: python3 main.py [--json] [--quiet] [--max N] FILE [FILE ...]
Exit status: 0 nothing found, 1 findings, 2 a file could not be read.
MIT License. See LICENSE.
"""
import argparse
import json
import os
import sys

import ipaddress


def check(text, base="."):
    """Return (line, message) for conflicting or malformed hosts entries."""
    out, seen = [], {}
    for n, raw in enumerate(text.splitlines(), 1):
        f = raw.split("#", 1)[0].split()
        if not f:
            continue
        try:
            ip = ipaddress.ip_address(f[0])
        except ValueError:
            out.append((n, f"'{f[0]}' is not an IP address"))
            continue
        if len(f) < 2:
            out.append((n, f"{f[0]} has no hostname"))
            continue
        for host in f[1:]:
            k = (host.lower(), ip.version)
            if k not in seen:
                seen[k] = (ip, n)
            elif seen[k][0] != ip:
                out.append((n, f"{host} maps to {ip} here and to {seen[k][0]} on line {seen[k][1]}"))
    return out



def main(argv=None):
    ap = argparse.ArgumentParser(prog="vusok", description="Reads an /etc/hosts style file and reports hostnames that map to more than one address, and bad entries.")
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
            print(f"vusok: {path}: {e}", file=sys.stderr)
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
