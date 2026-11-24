#!/usr/bin/env python3
"""
web-ctf solve skeleton — copy me per challenge, fill the TODOs, ship URL -> flag.

Every solve should end as one of these: no manual steps, prints the flag on the
last line, survives a box reset, and documents the bug at the top.

    <one-line vuln statement: stack, class STORED/EXECUTED/GATED/LEAKED, the sink,
     the filter if any, the primitive, how the flag is read>
"""
import re
import sys
import ssl
import urllib.parse
import urllib.request

BASE = sys.argv[1] if len(sys.argv) > 1 else "https://TARGET.chals.io"

_CTX = ssl.create_default_context()
_CTX.check_hostname = False
_CTX.verify_mode = ssl.CERT_NONE
FLAG_RE = re.compile(r'[A-Za-z0-9_]{2,15}\{[^}]{2,}\}')


def get(path_and_query: str) -> str:
    with urllib.request.urlopen(BASE + path_and_query, timeout=15, context=_CTX) as r:
        return r.read().decode("utf-8", "replace")


def post(path: str, data: dict | None = None, json_body: str | None = None) -> str:
    headers, body = {}, None
    if json_body is not None:
        headers["Content-Type"] = "application/json"
        body = json_body.encode()
    elif data is not None:
        headers["Content-Type"] = "application/x-www-form-urlencoded"
        body = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(BASE + path, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=15, context=_CTX) as r:
            return r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.read().decode("utf-8", "replace")


def extract_block(html: str) -> str:
    """Pull the visible text out of the result region — adjust the regex per target."""
    m = re.search(r'class="results">(.*?)</div>\s*</div>', html, re.S)
    block = m.group(1) if m else html
    return re.sub(r"<[^>]*>", " ", block).strip()


def main() -> None:
    import time
    _t0 = time.monotonic()
    print(f"[*] target: {BASE}")

    # TODO: build the exploit request. Example (SQLite UNION behind a case-filter):
    # payload = ("zzz') UnIoN SeLeCt group_concat(title,':'),id,"
    #            "group_concat(description,':') FrOm books WhErE is_secret=1-- -")
    # html = get("/?search=" + urllib.parse.quote(payload))
    payload = "REPLACE_ME"
    html = get("/?search=" + urllib.parse.quote(payload))

    print("[*] extracted:\n    " + extract_block(html).replace("\n", "\n    "))

    m = FLAG_RE.search(html)
    print(f"\n[+] FLAG: {m.group(0)}" if m else "\n[-] no flag; inspect the response above")
    print(f"[*] solve.py runtime: {time.monotonic() - _t0:.1f}s")


if __name__ == "__main__":
    main()
