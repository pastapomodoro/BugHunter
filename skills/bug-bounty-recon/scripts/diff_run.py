#!/usr/bin/env python3
"""Show what is new in this recon run compared to the previous one.

Compares matching files in two run directories line by line and prints only
the lines present in --curr but not in --prev. With no previous run, every
line counts as new (the baseline). Comparison is order-independent and
ignores blank lines; each file is reported separately.
"""
import argparse
import os
import sys


def lines(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return {ln.strip() for ln in f if ln.strip()}
    except FileNotFoundError:
        return set()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--prev", default="", help="previous run directory (may be empty)")
    p.add_argument("--curr", required=True, help="current run directory")
    p.add_argument("--files", nargs="*",
                   default=["subs.txt", "resolved.txt", "live.txt",
                            "urls.txt", "findings.txt"],
                   help="file names to compare inside each run directory")
    a = p.parse_args()

    if not os.path.isdir(a.curr):
        sys.exit(f"current run directory not found: {a.curr}")
    baseline = not (a.prev and os.path.isdir(a.prev))
    if baseline and a.prev:
        print(f"note: previous run {a.prev!r} not found; treating as baseline",
              file=sys.stderr)

    total_new = 0
    for name in a.files:
        curr = lines(os.path.join(a.curr, name))
        if not curr:
            continue
        prev = set() if baseline else lines(os.path.join(a.prev, name))
        new = sorted(curr - prev)
        label = "baseline" if baseline else f"+{len(new)} new"
        print(f"\n== {name} ({label}, {len(curr)} total) ==")
        for line in new:
            print(line)
        total_new += len(new)

    tag = "baseline" if baseline else "new since previous run"
    print(f"\n{total_new} {tag}", file=sys.stderr)


if __name__ == "__main__":
    main()
