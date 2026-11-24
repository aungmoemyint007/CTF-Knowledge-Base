#!/usr/bin/env python3
import re
import sys
from urllib.parse import urljoin

import requests


DEFAULT_BASE = "https://6cead6e7-1065-44fe-bd80-f18b62b743d2.challs.scriptsorcerers.xyz/"
FLAG_RE = re.compile(r"scriptCTF\{[^}]+\}")


def main() -> int:
    base = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_BASE
    if not base.endswith("/"):
        base += "/"

    session = requests.Session()
    robots = session.get(urljoin(base, "robots.txt"), timeout=10)

    paths = ["/the-best-robot"]
    for line in robots.text.splitlines():
        key, _, value = line.partition(":")
        if key.strip().lower() == "disallow" and value.strip():
            path = value.strip()
            if path not in paths:
                paths.append(path)

    for path in paths:
        response = session.get(urljoin(base, path.lstrip("/")), timeout=10)
        match = FLAG_RE.search(response.text)
        if match:
            print(match.group(0))
            return 0

    raise SystemExit("flag not found in robots.txt disallowed paths")


if __name__ == "__main__":
    raise SystemExit(main())
