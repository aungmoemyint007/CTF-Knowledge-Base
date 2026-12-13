# Methodology — the web-ctf loop

`recon → surface → probe → fingerprint → exploit → bank`. Non-linear: loop back the moment a step reveals something new.

## Recon (free wins first)
1. `scripts/probe.sh <url>` — server header, version, methods, robots, leak-file sweep.
2. Read the stack from the header. It gates which EXECUTED bugs exist:
   - `Werkzeug/… Python/…` ⇒ Flask ⇒ suspect Jinja2 SSTI, Python pickle, `sqlite3`.
   - `nginx`/`Apache` + `.php` ⇒ type juggling, `php://` wrappers, `unserialize`.
   - `Express`/no header + JSON ⇒ prototype pollution, `child_process`, NoSQLi.
3. Grab source if leaked (`/.git/`, `.bak`, `.js.map`, `/source`, `/app.py`). Source turns guessing into reading — always worth 2 minutes.
4. View HTML source + comments; note every hint (challenge flavor text often names the bug: "forbidden", "template", "admin only", "legacy").

## Surface (enumerate every input)
List each place your bytes reach the server: query params, form fields, JSON keys, path segments, cookies, and request headers the app reads (`X-Forwarded-For`, `Host`, `Referer`, `User-Agent`). Each is a candidate sink. Note the *response* for a benign value so you have a baseline to diff.

## Probe (differential, one class at a time)
For each input, run the cheap detectors and **diff against baseline** (see reference/bug-classes.md):
- quote/int → SQLi
- `{{7*7}}` / `${7*7}` → SSTI
- `../etc/passwd` → LFI
- `; id` → cmdi
- `{"$ne":null}` → NoSQLi
- id swap → IDOR
Automate the diff (`scripts/inject.py`) so a one-byte change is visible. A blocked payload = a filter to characterize (reference/filter-bypass.md), not a dead end.

## Fingerprint (never guess the payload)
Read the error / behavior to identify the exact engine and query shape before writing the exploit (reference/sqli.md §2–3, bug-classes.md engine tells). Knowing "SQLite, inside parentheses, keyword filter strips exact-case `union`" makes the payload obvious instead of trial-and-error.

## Exploit (get a primitive, then take the flag)
1. Establish the primitive (read/exec/bypass).
2. **Enumerate**, don't guess: schema (`sqlite_master`/`information_schema`), filesystem (`ls /`), env.
3. Dump broadly to the flag (group_concat / string_agg / one `cat /flag*`).
4. Watch for the flag format (`bronco{...}`, `flag{...}`, `CTF{...}`) — grep for it in every response.

## Bank (§7)
Write `solve.py` (copy `scripts/template.py`), then update `solve-log.md` and fold new tricks into the reference/scripts. A lesson not written is a lesson re-paid.

## When stuck
- Re-read the challenge text — CTF flavor almost always points at the class.
- Force a *distinct* signal; stop trusting the friendly "not found" message.
- Widen the surface: headers, cookies, second-order (input stored then rendered elsewhere), chained bugs (LFI→source→creds, SSRF→internal→flag).
- Diff two near-identical requests; the delta is the bug.
