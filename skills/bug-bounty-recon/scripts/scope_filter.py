#!/usr/bin/env python3
"""Keep only in-scope hosts/URLs. Reads stdin, writes matching lines to stdout.

Rules, one per line: example.com (that host only), *.example.com (subdomains
only), an IP or a CIDR. Exclusions always win. Blank lines and # are ignored.
"""
import argparse
import ipaddress
import sys
from urllib.parse import urlsplit


def ip(value):
    try:
        return ipaddress.ip_address(value)
    except ValueError:
        return None


def load(path):
    rules = []
    with open(path, encoding="utf-8") as f:
        for n, raw in enumerate(f, 1):
            rule = raw.split("#", 1)[0].strip().lower().rstrip(".")
            if not rule:
                continue
            try:
                rules.append(ipaddress.ip_network(rule, strict=False))
                continue
            except ValueError:
                pass
            name = rule[2:] if rule.startswith("*.") else rule
            if not name or any(c in name for c in "*/:@ \t"):
                sys.exit(f"{path}:{n}: unsupported rule {rule!r} "
                         "(use host, *.host, IP or CIDR)")
            rules.append(rule)
    return rules


def host_of(line):
    # Tools disagree on which host a URL with a backslash points to: reject.
    if "\\" in line:
        return None
    if ip(line):
        return line
    try:
        host = urlsplit(line if "://" in line else "//" + line).hostname
    except ValueError:
        return None
    if not host or any(c in host for c in " \t%"):
        return None
    return host.rstrip(".")


def matches(host, rules):
    addr = ip(host)
    for r in rules:
        if isinstance(r, str):
            if r.startswith("*."):
                if not addr and host.endswith(r[1:]):
                    return True
            elif host == r:
                return True
        elif addr and addr.version == r.version and addr in r:
            return True
    return False


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("-s", "--scope", required=True)
    p.add_argument("-x", "--exclude", required=True)
    a = p.parse_args()
    scope, excluded = load(a.scope), load(a.exclude)
    if not scope:
        sys.exit("empty scope: nothing is allowed")
    kept = dropped = 0
    for raw in sys.stdin:
        line = raw.strip()
        if not line:
            continue
        host = host_of(line)
        if host and matches(host, scope) and not matches(host, excluded):
            print(line, flush=True)
            kept += 1
        else:
            dropped += 1
    print(f"scope: {kept} kept, {dropped} dropped", file=sys.stderr)


if __name__ == "__main__":
    main()
