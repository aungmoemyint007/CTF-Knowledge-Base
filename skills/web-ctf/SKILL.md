---
name: web-ctf
description: Web-exploitation CTF solving (any stack — Flask/Werkzeug, PHP, Node/Express, Ruby, Java, static). Use for ANY web challenge — "solve this site", search/login/upload/API boxes, and the classic bug classes: SQL injection (UNION/boolean/blind/error), NoSQLi, SSTI (Jinja2/Twig/Freemarker/ERB), command injection, LFI/path traversal, XXE, SSRF, auth/JWT bypass, IDOR, deserialization, XSS-to-flag, WAF/keyword-filter bypass, and info-leak via source/git/backup files. Routes to reference/ (bug-class detection tables, payloads, filter-bypass tricks, error-message fingerprints), playbooks/ (methodology, sqli, ssti-cmdi, auth-idor), and scripts/ (probe.sh recon, inject.py fuzzing/UNION helper, template.py solve skeleton). Trigger when the user gives a challenge URL, says web ctf, "get the flag off this site", "bypass this filter/login", mentions a search box / query param / upload, or hands over web app source. After EVERY solve, run the §7 ritual: append the lesson to solve-log.md and fold generalizable takeaways into reference/playbooks/scripts. Authorized/CTF targets only.
---
# web-ctf

Web exploitation, loop-driven. The goal is never "run a scanner" — it is **find the one server-side sink that trusts your input, prove it with a differential probe, then drive it to disclose the flag**, leaving behind a clean, re-runnable `solve.py`.

> Scripts live in `scripts/` and are the fast path. `probe.sh` fingerprints a target in one shot (server header, methods, robots, common leak files). `inject.py` is a differential-probe + UNION helper (encodes payloads, diffs responses, extracts the marked block). `template.py` is a solve skeleton you copy and fill.

---

## 0. Before anything: scope

CTF challenge, your own lab, or an authorized engagement only. A challenge URL from a CTF platform (`*.chals.io`, `*.ctf.*`, an event's scoreboard) is fair game. If a "target" is someone's production site you weren't authorized to test, stop and ask. Everything below assumes a challenge you were given.

---

## 0.5 Competition mode — WHITEBOX beats blackbox, speed is the score

**If the challenge source is on disk (a `src/`, a Dockerfile, an `init.sql`), this is a WHITEBOX audit, not a probe hunt. Read → name the exact sink & bypass → write `solve.py` → fire ONCE.** The blackbox loop (probe.sh, diff every response, fuzz candidates) is for when you have *only a URL*. Mixing them wastes the most tokens — you burn requests empirically re-discovering what the source already tells you for free.

**The whitebox loop (do this, in order, once):**
1. `find src -type f` + read every PHP/py/js route and every `.sql`/Dockerfile/entrypoint. ~2 min.
2. **Trace tainted input to sinks by hand.** For each user input, where does it reach a query / template / `curl` / `system` / file op? Write the vuln as one sentence *with the payload named* (see §1). Read the Dockerfile: a **random flag filename** (`rand -hex`) = RCE mandatory; a flag env var = you need to read env; a plain `/flag.txt` = file-read is enough.
3. **Match each guard to a known bypass from `reference/` — do NOT empirically test whether the guard holds.** PHP `parse_url`+regex host check → `reference/filter-bypass.md` §"PHP URL-parser SSRF bypass" gives the payload. A keyword strip → same file. Second-order path (input filtered at entry A but not at write-path B) → note it. You already *know* the guard is bypassable because you can read it; find the matching payload, don't rediscover it against the box.
4. Write `solve.py` for the **whole chain** and run it once. Debug from its output, not from a dozen manual `curl`s.

**Anti-patterns that cost the last solve (never do these when source is present):**
- Running `dig`/`nslookup` against public resolvers or writing a candidate-enumeration harness to *test* a bypass you can read in the source. If the code parses the host with `parse_url` and checks a suffix regex, the bypass is a table lookup, not an experiment.
- Assuming DNS rebinding / external infra. §1's complexity-trap rule is doubly true in whitebox: the source will *show* you a one-line parser desync or a second-order write-path long before rebinding is real. If a "web" solve has you provisioning DNS, stop and re-read the filter.
- Probing the live box more than ~2–3 times before `solve.py` exists. Each manual probe that isn't building the script is wasted; put the logic in the script and let its output be your oracle.

Rule: **source present ⇒ audit and one-shot. Only a URL ⇒ blackbox loop below.** Name the full chain before the first request.

### Start the clock (competition mode)
This is timed. **The instant you begin a challenge, record the wall-clock start** — one line, e.g. `⏱ start: 14:02:11`. When the flag drops, report elapsed (`⏱ solved in 9m`) and, in the §7 log entry's `time:` field, note the **single biggest time-sink** so the next solve is faster. Every `solve.py` (from `scripts/template.py`) prints its own runtime on the last line — that's the *machine* time; the number that matters for competition is *your* first-look-to-flag time, which is dominated by thinking, not requests. Checkpoints to stay honest:
- Whitebox (source present): if you're **>5 min from first look without a one-sentence chain**, you're reading too passively — force the sentence. If you're **>10 min without `solve.py` started**, stop analyzing and start scripting; debug from its output.
- Blackbox (URL only): if you're **>3 probes deep with no differential signal**, you're fuzzing blind — re-read §1, re-pick the flag shape.
- **Any minute spent on infra (DNS, callbacks, tunnels) before the cheap bypass is proven dead is a timed loss.** The clock makes the complexity-trap penalty visible: that's the point.

---

## 1. Mental model — where does the flag live?

Web flags come in a few shapes. **Name the shape before you fuzz** — it decides your whole approach.

```
STORED     the flag is a row/file/env var the app already has but won't show you.
           (a "secret" DB record, /flag.txt, an admin-only page, a hidden column).
           → you need READ primitive: SQLi, LFI, IDOR, path traversal, info-leak.
EXECUTED   the app evaluates your input as code/template/query/command.
           → SSTI, SQLi, command injection, deserialization, XXE. You get RCE-ish
             power; use it to read the flag (env, fs, another table).
GATED      the flag is behind a check you must pass, not a data store.
           (login, JWT role, price/quantity logic, upload type, OTP).
           → you bypass the check: auth bypass, mass-assignment, race, JWT alg confusion.
LEAKED     the flag or the key to it is already exposed if you look.
           (git dir, .bak/.swp source, source map, comment, backup, verbose error).
           → recon finds it; no exploit needed. ALWAYS check this first — it's free.
```

Say it as one sentence: *"Flask search box, flag is a STORED secret row hidden by `is_secret=1`; the query is injectable and behind a keyword filter — UNION it out with mixed-case keywords."* That line is the whole solve.

### The recon-first rule (free wins)
Before any clever payload, spend 60 seconds on LEAKED: `robots.txt`, `/.git/`, `/.svn/`, `*.bak`/`*~`/`.swp` of known files, `/source`, `/app.py`, source maps (`.js.map`), HTML comments, and **verbose error pages**. Half of "web" challenges are won here. `scripts/probe.sh` automates the sweep.

### Decision tree

```
Just got the URL?               → scripts/probe.sh <url>   (server, headers, methods, robots, leak files)
Source/git leaked?              → read it; the sink is now visible → playbooks/methodology.md §recon
Input reflected in a page?      → test template eval {{7*7}} / ${7*7} → SSTI  → playbooks/ssti-cmdi.md
Input hits a DB (search/login/id)?
   quote breaks it? error?      → SQLi. fingerprint engine by error → playbooks/sqli.md + reference/sqli.md
   JSON body / Mongo?           → NoSQLi ($ne/$gt/$regex)            → reference/bug-classes.md
Login / role / token gate?      → auth bypass, JWT (alg=none/confusion), mass-assign → playbooks/auth-idor.md
Numeric/uuid id in URL or body? → IDOR: increment/swap; check other users' objects   → playbooks/auth-idor.md
File read / include / fetch?    → LFI/traversal (../, php://filter), SSRF (169.254)   → reference/bug-classes.md
   SSRF behind a filter?        → try in ORDER: raw literal loopback → HPP/desync → alt IP enc → rebind LAST
Upload?                         → type/extension/magic bypass → webshell/XXE          → reference/bug-classes.md
Payload blocked / mangled?      → it's a FILTER, not a wall → reference/filter-bypass.md
Nothing obvious?                → enumerate params/paths, diff every response         → playbooks/methodology.md
```

### The complexity trap — try the CHEAP bypass before building infrastructure
**Before you build a DNS-rebinding server, a redirect chain, a custom TCP tool, or any external infra, spend 5 minutes proving the simple bypass fails first.** Elaborate-looking defenses are usually decoys. On HTB Offlinea I burned an hour writing a multi-A DNS-rebinding server because I saw `dnspython` + `TTL>=40` + a PHP private-IP filter — none of it mattered. The real solve was two lines: **HTTP Parameter Pollution** (front-end and back-end disagree on which duplicate `?url=` wins — PHP takes the last, Werkzeug/Flask/Express take the first) to feed the validator a decoy while the sink got a **raw `http://127.0.0.1:5000/`**, which the inner filter allow-listed via an `ipaddress.ip_address()` literal-IP fast-path.

Rules that keep you out of the hole:
- **Anti-rebinding defenses on the INNER service mean nothing if you can bypass the OUTER validator** (HPP, request smuggling, a redirect the filter doesn't re-check) or if the sink accepts a **literal** loopback (`127.0.0.1`, `[::1]`, `[::ffff:7f00:1]`).
- **When one hop forwards a raw query string to another, that's an HPP oracle** — the two parsers almost never agree on duplicate keys. Show the checker a safe value, hand the sink the payload.
- **Infra (rebinding, callbacks, tunnels) is the LAST resort**, only after literals, desync, and encodings are all proven dead. If you catch yourself provisioning a VPS/DNS for a "web" challenge, stop and re-read the filter — you're probably missing a one-liner.

---

## 2. Triage (always first)

```bash
scripts/probe.sh https://target.chals.io
```

It reports: `Server:` header (Werkzeug→Flask/Python, nginx+PHP, Express→Node, Werkzeug version → Python version), allowed methods, `robots.txt`, and probes a list of leak files (`/.git/config`, `/app.py`, `/source`, `.bak`, source maps). Read the header first — **the stack tells you which EXECUTED bugs are even possible** (Werkzeug ⇒ suspect Jinja2 SSTI; PHP ⇒ type juggling / `php://` wrappers; Node ⇒ prototype pollution / `child_process`).

Then, by hand, map the input surface: every query param, form field, JSON key, header the app reads, cookie, and path segment. Each is a candidate sink.

---

## 3. The differential probe (the core skill)

You confirm a bug by **making the app behave differently for two inputs that should behave the same**. One request proves nothing; the *diff* proves everything.

- **SQLi:** `x'` vs `x''` vs `x` — a break on odd-quote, heal on even-quote = SQL. A raw DB error string is a gift (it names the engine).
- **SSTI:** `{{7*7}}` → `49` but `{{7*'7'}}` errors = Jinja2; `${7*7}` → `49` = Freemarker/Spring; `#{7*7}` = Ruby. `{7*7}` staying literal = not template.
- **Boolean/blind:** `id=1 AND 1=1` vs `id=1 AND 1=2` — same page vs different page = injectable even with no output.
- **Filter:** send the blocked token verbatim and read it back in the error/echo. If `UNION`→gone but `UnIoN`→survives, the filter is case-specific. If `ORDER`→`DER`, it's stripping the substring `or`.

Automate the diff — eyeballing HTML misses one-char changes. `scripts/inject.py` sends a payload list and prints only the response fingerprint (status, length, marked block, any DB error) so differences pop.

---

## 4. Fingerprint the engine before you exploit

Don't guess the payload — read the error. `reference/sqli.md` and `reference/bug-classes.md` carry the tables. Quick tells:

| You see… | Engine / bug | Next move |
|---|---|---|
| `near "...": syntax error` | **SQLite** | UNION-based; `sqlite_master` for schema |
| `You have an error in your SQL syntax ... MySQL` | MySQL/MariaDB | `information_schema`, `--` needs trailing space |
| `unterminated quoted string` / `psql` | PostgreSQL | `::text` casts, `string_agg`, stacked queries |
| `jinja2.exceptions` / `{{7*7}}`→`49` | Jinja2 SSTI (Flask) | `{{cycler.__init__.__globals__.os...}}` |
| `freemarker` / `${7*7}`→`49` | Freemarker | `<#assign ...>` / `Execute` |
| `SyntaxError: Unexpected token` (JSON) | Node | prototype pollution / `child_process` |

---

## 5. Read the schema, then take the flag

Once you have a read/exec primitive, **enumerate, don't guess table/column names**:

- **SQLite:** `SELECT sql FROM sqlite_master` → every `CREATE TABLE`. Then the suspicious column (`is_secret`, `is_admin`, `hidden`, `flag`).
- **MySQL/PG:** `information_schema.tables` / `.columns`.
- **SSTI/cmdi:** `env`, `cat /flag*`, `ls -la /`, read app source for the real query.

The flag is usually one `WHERE is_secret=1`, one env var, or one file away. Dump broadly (use `group_concat`/`string_agg`) so you don't round-trip per row.

---

## 6. Bank it in a re-runnable script

Every solve ends as a `solve.py` that goes URL → flag with no manual steps (copy `scripts/template.py`). It documents the vuln, survives the box being reset, and is what you hand a teammate. Print the flag on the last line, then its runtime.

When using WSL through PowerShell, do not fight shell quoting for exploit strings. SSTI, SQLi, JSON parser differentials, command-injection payloads, and anything with quotes/braces/`$`/backticks belongs in `solve.py`, a payload file, or stdin. Keep the `wsl.exe` command to `python solve.py [BASE]`; debug from script output instead of rebuilding fragile one-liners.

**Save the canonical copy into the skill: `web-ctf/solves/<challenge>.py`** (kebab-case the challenge name, e.g. `solves/interstellar.py`). This is the permanent, portable library — it travels with the skill, unlike a copy left in a challenge directory that gets wiped when the box resets or the workdir is cleaned. If you also drop a `solve.py` in the challenge's own dir for convenience, fine — but the `solves/` copy is the one that must exist. Take the target `BASE` as `sys.argv[1]` with a hardcoded default, so the same file re-runs against a fresh instance. The `solve:` field in the §7 log entry points at this `solves/<challenge>.py` path.

---

## 7. Bank the lesson (MANDATORY — do this the moment the flag drops)

Solving is half the value; the other half is **growing this skill**. The instant the flag lands, before moving on:

1. **Save the canonical `solve.py` to `web-ctf/solves/<challenge>.py`** (§6) and **append an entry to `solve-log.md`** using the template there — class (STORED/EXECUTED/GATED/LEAKED), stack, the sink, the filter (if any), the technique that cracked it, *what was new or cost time*, the reusable takeaway, elapsed `time:`, and the `solves/<challenge>.py` path.
2. **Fold each generalizable lesson into the right file**, so next time it's automatic:
   - a time-sink or footgun → `reference/gotchas.md`
   - an engine/error-string fact → `reference/sqli.md` / `reference/bug-classes.md`
   - a filter-evasion trick → `reference/filter-bypass.md`
   - a new technique or cleaner recipe → the matching `playbooks/*.md`
   - a reusable snippet → a `scripts/*` helper (with a comment on *why*)
3. **If a script had a sharp edge, fix the script** — don't just note it.

Rule of thumb: if you said "ah, *that's* the trick" or "that wasted 20 minutes", it belongs in a file. A solve that teaches nothing new still gets a one-line log entry. Never skip this — a lesson not written is a lesson re-paid.

### Detailed writeup (MANDATORY)

Alongside the canonical `solve.py` and the `solve-log.md` entry, save a detailed `writeup.md` for every solved challenge. Write it like a teammate handoff: identify the trusted sink, the decisive differential probe, the bypass, and the exact path from URL to flag.

Minimum writeup shape:

1. `Summary` — stack, bug class, and final read/exec/bypass result.
2. `Recon` — what the source, headers, routes, or early probes established.
3. `Vulnerability` — the exact sink and the exact guard/filter/check around it.
4. `Exploit strategy` — the shortest honest explanation of the attack chain.
5. `Payload details` — the concrete payloads, parser differentials, schema reads, or bypass mechanics that mattered.
6. `Final solver` — point at the canonical `solve.py` and expected output.
7. `Lessons learned` — reusable filters, parser quirks, or workflow corrections.

Prefer exact evidence over generic bug-class explanation. If source was present, explain the read-trace to sink; if blackbox, explain the differential probe that proved it.

### 8. Clean state (MANDATORY)

After banking the solve, reset challenge state before moving on:

1. Preserve the canonical `solves/<challenge>.py`, solve log, and reusable references/scripts.
2. Remove or quarantine cookies, tokens, downloaded dumps, request transcripts, temporary payloads, and server-specific artifacts.
3. Close proxy/browser/tunnel sessions and clear challenge-local scratch files; never place credentials or live secrets in the skill.
4. Confirm the solver still runs from a clean environment and contains no accidental target-specific state beyond its documented URL/default.

---

## Layout

```
web-ctf/
├── SKILL.md                     ← you are here
├── solve-log.md                 lessons banked from every solve (UPDATE AFTER EACH WIN — §7)
├── reference/
│   ├── bug-classes.md           per-class: detection probe, confirm, exploit, flag-read (SQLi/NoSQLi/SSTI/cmdi/LFI/SSRF/XXE/IDOR/upload/JWT/deserialization)
│   ├── sqli.md                  engine fingerprints, UNION/boolean/error/blind recipes, schema queries per DB
│   ├── filter-bypass.md         WAF/keyword-filter evasion: case, double-write, comments, encoding, no-quote, no-space, no-comma
│   └── gotchas.md               the silent killers (comment stripping, paren-wrapped LIKE, url-encoding, response-diff traps)
├── playbooks/
│   ├── methodology.md           the recon→surface→probe→fingerprint→exploit loop in depth
│   ├── sqli.md                  full SQLi workflow incl. filtered UNION and blind extraction
│   ├── ssti-cmdi.md             template-eval detection → sandbox escape → RCE → flag
│   └── auth-idor.md             login/JWT/role bypass, IDOR enumeration, mass-assignment, race
└── scripts/
    ├── probe.sh                 one-shot recon: header, methods, robots, leak-file sweep
    ├── inject.py                differential-probe + UNION helper (encode, diff, extract marked block)
    └── template.py              copy-me solve skeleton (URL → flag)
```
