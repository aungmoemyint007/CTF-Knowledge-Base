# Gotchas — the silent time-sinks

Things that make a solve look impossible when it isn't. Add to this after every "that wasted 20 minutes".

## Don't build DNS-rebinding infra before checking the simple bypass (HPP proxy desync)
The single biggest time-sink of the Offlinea solve: I saw the inner service's anti-SSRF defenses (`dnspython` resolve vs 8.8.8.8, `TTL>=40`, a PHP private-IP range check) and immediately started building a **multi-A DNS-rebinding server** + IPv4-mapped-IPv6-localhost payloads. All of it was a **decoy**. Two rules that would have saved the hour:

- **A front-end that forwards the RAW query string to a back-end is an HTTP-Parameter-Pollution oracle.** Front-ends and back-ends disagree on which duplicate wins:
  | Parser | `?url=A&url=B` yields |
  |---|---|
  | PHP `$_GET` | **B** (last) |
  | Werkzeug/Flask `request.args.get` | **A** (first) |
  | Express/`qs`, Node | **A** (first, as array `[A,B]`→first) |
  | ASP.NET | `A,B` (comma-joined) |
  So send `url=<evil>&url=http://example.com/`: the **validator** (PHP, reads last) sees a clean public URL that passes every filter — private-IP check, `200`-check, even a `/[{}]/` blocklist — while the **sink** (Flask, reads first) gets `<evil>` verbatim. The outer filter never inspects your real payload. This alone defeats the whole challenge.
- **Check whether the inner SSRF filter accepts a literal loopback IP before doing anything clever.** `is_request_safe()` did `ipaddress.ip_address(hostname); return True` as a *fast-path for IP literals* — so `http://127.0.0.1:5000/` passes instantly, never reaching the TTL/rebinding logic. Anti-rebinding defenses (low-TTL blocks, `TTL>=40`, `gethostbyname` range checks) are **worthless if the sink allow-lists raw `127.0.0.1`/`::1`/`[::ffff:7f00:1]`**, or if HPP lets you skip the outer validator entirely. Rebinding is a *last resort*, only when the sink itself resolves a hostname AND rejects literals AND there's no parser-desync upstream.

**Order of attack for layered SSRF filters:** (1) raw literal loopback to the sink; (2) HPP / request-smuggling desync between the hops; (3) alternate IP encodings (decimal/hex/`::ffff:`); (4) *then* DNS rebinding. Never start at (4).

## JSON body parser differential — validate one parse, forward another (Go vs Python)
Same idea as HPP but on a **JSON body**, not a query string. A front-end parses a field, gates on it, then forwards the **raw bytes** to a back-end written in another language. The two JSON parsers disagree on key handling, so you split one field into two values:

| Parser | Key match | Duplicate keys `{"k":A,"K":B}` |
|---|---|---|
| Go `encoding/json` → struct field (tag `json:"k"`) | **case-INsensitive** | **LAST wins** (B binds to the field) |
| Python `json`/Flask `data['k']` (dict) | case-Sensitive | **FIRST wins** (A) |
| Node `JSON.parse` (object) | case-Sensitive | **LAST wins** (B) |
| Ruby `JSON.parse` (hash) | case-Sensitive | **LAST wins** (B) |

HTB Cosmic/Space Explorer: Go handler `switch requestData.Action` allow-listed `getcosmic`, hard-denied `getSecureCode`, and on `getcosmic` forwarded the **unmodified body** to an internal Flask that returns the flag for `action=="getSecureCode"`. Payload `{"action":"getSecureCode","Action":"getcosmic"}` → Go binds `Action`=`getcosmic` (case-insensitive, last-dup-wins) so it passes the gate and forwards the raw body; Flask reads exact-case `data['action']`=`getSecureCode` and leaks the flag. One request, no encoding, no infra.

**Rule:** whenever one language parses+gates a JSON field and forwards the same bytes to a *different* language, try duplicate keys and case variants (`action`/`Action`/`ACTION`). Go's struct unmarshalling is the standout — case-insensitive + last-duplicate-wins means it almost always disagrees with a downstream Python/exact-case consumer.

## Injection is inside parentheses
`UNION` giving `near "UNION": syntax error` (not a column-count error) almost always means the query is `WHERE (col LIKE '%x%' OR col2 LIKE '%x%')` and your injection sits inside the `(...)`. **Close the paren before UNION:** `x') UNION SELECT ...`. Add more `)` if you see `near ")"`. This single insight unlocked BroncoCTF Forbidden Archives.

## Multi-column search ⇒ matches look "wrong"
When a search hits `title OR author OR description`, a term can match a row via a column you can't see (searching `orld` returned a book with no "orld" in its title — it matched the description). Don't conclude "not substring / weird logic" — it's just matching a hidden column. Confirm by dumping all columns.

## The "no results" message doubles as the error/empty state
Many apps render the same "nothing found" text for *no rows*, *filtered-out rows*, and *swallowed SQL error*. Blank ≠ safe. Force a **distinct** signal (a real DB error, a boolean-true page, a UNION-echoed marker) instead of trusting the friendly message.

## Comment terminators
- MySQL `--` needs a trailing char: use `-- -` or `#`. A bare `--` silently fails and you'll blame your payload.
- If `--` is filtered, **balance** the appended suffix instead (close the string/paren the app adds).
- `#` in a URL must be encoded `%23` or it's treated as a fragment and never sent.

## URL-encoding your payload
`+`, `&`, `#`, `%`, spaces, `;` all change meaning in a query string. Always `urllib.parse.quote` the payload (see `scripts/inject.py`) — a lone `&` truncates your injection into a new parameter.

## Newlines break your HTML greps
`sqlite_master.sql` and multi-line values contain `\n`; a `grep -oP '<h3>\K[^<]+'` stops at the newline and you get half the schema. `replace(sql,char(10),' ')` in SQL, or parse with `tr '\n' ' '` before extracting.

## Case-insensitive LIKE vs case-sensitive filter
SQLite/MySQL `LIKE` is case-insensitive for ASCII, so `wOrld` still matches `World` in data — but a case-sensitive *filter* won't catch `wOrld`. That gap (match succeeds, filter misses) IS the bypass.

## Response diffing beats eyeballing
A boolean-blind true/false can differ by one byte or only in Content-Length. Compare status + length + a hash of the body, not the rendered page. Automate it.

## Werkzeug/Flask debug ≠ SSTI
`{{7*7}}` reflected *literally* as `{{7*7}}` in a `value="..."` attribute means it's **not** template-evaluated there — the reflection is just HTML, not Jinja. SSTI needs the input to pass through `render_template_string`, not `render_template(... , x=input)`. Don't chase SSTI on a literal reflection; pivot to the real sink (often the DB).

## Trailing-slash / method / host routing
A 404 on `/flag` doesn't mean no route — try `/flag/`, other methods (`OPTIONS`/`POST`), and read the `Allow` header. Werkzeug redirects `/x` ↔ `/x/`.

## JS type-confusion on JSON-body validation gates (Node/Express/Hono)
When code treats a `req.json()` value as a string but never enforces it, forge the *type*. Two coercion quirks recur:
- **String `.length` beats numeric checks.** Send an object with `length` as a **string**: `{"length":"1000"}`. A guard like `if (x.length < 1000)` coerces the string in the `<` comparison (`"1000" < 1000` → `1000 < 1000` → false), so a fake length passes a numeric gate with no real payload.
- **`Array(nonNumber)` builds a 1-element array.** `Array("1000")` is `["1000"]` (length 1), *not* a sparse 1000-slot array. So `Array(x.length).keys()` collapses a "check every index" loop to a **single iteration at index 0** — you only need `x[0]` and `x[x.length-1]` to satisfy the check, not the whole range.
- Combine them: object with `length:"N"`, plus `"0"` and `"N-1"` set to matching values, defeats a per-index scan in a tiny body.
- **Tell:** a suspiciously tight `client_max_body_size` (e.g. 75 bytes) next to a "must be ≥1000 long" rule signals the intended path is a compact non-string type, not a brute payload. Also try arrays and `{"length":N,...}` to forge indexed access anywhere a string is assumed.

## JWT: local-file JWKS + any file-write = admin forgery (beats alg-confusion)
When `verify_token` builds a `PyJWKClient("file:///.../jwks.json")` and re-reads it each
call, RS256→HS256 confusion is usually DEAD (`algorithms=[signing_key.algorithm_name]`
pins to the JWK's `alg:RS256`). Don't fight it. If you have ANY arbitrary file-write
primitive (e.g. unsanitized upload `file.save(DIR+"/"+file.filename)` — Werkzeug 3.x does
NOT strip `../` from multipart filenames), overwrite the jwks file with YOUR public JWK,
then sign tokens offline with your matching private key + same kid. verify_token trusts
whatever public key is in the file. Confirm by re-fetching the served jwks and checking kid.

## "Fresh login 302s / 401s everywhere" → kid-diff BEFORE debugging your payload
On a shared or poisoned instance, a just-issued token can fail auth for EVERYONE if the
signing key and the verification JWKS drifted apart (e.g. a prior solver's traversal write
to `keys/private_key.json` left the served `jwks.json` stale). Symptom: every authed
endpoint 401/302, no exploit reachable. Diagnose in 3 lines: decode `token.header.kid` and
compare to the served `/static/.well-known/jwks.json` kid. If they differ, the box is
broken, not your exploit — request a real container respawn (app restart re-runs key setup
and regenerates a matching pair). Never burn an hour "fixing" a payload against a dead box.

## Masked/derived signing keys: try mask CYCLED before truncated; printable ASCII confirms
A diagnostics/debug endpoint that leaks `masked_key_b64` + `mask_derivation: SHA256(release)`
means real_key = base64_decode(masked) XOR mask. When the key is longer than the mask
(e.g. 43-byte key, SHA256 mask = 32 bytes), the mask is usually CYCLED to full length, not
truncated to 32. The tell: cycling yields a fully-printable ASCII key
(`mK5GMRmGAFVyHeL09ZnNT-Ly9cynzbwL-XbNa8qyIZI`) while truncating yields garbage. Printable
decode = correct derivation. Then forge with the header `kid` whose key you actually derived
(per-role kids like `user-v1` vs `ops-v3` are SEPARATE keys — wrong kid = silent 302-to-login).

## ColdFusion returns HTTP 200 for MISSING .cfm — so hand-guessing filenames is worthless
On Adobe ColdFusion, a request for a nonexistent `.cfm` renders `coldfusion.runtime.TemplateNotFoundException: File not found` **with HTTP status 200**, not 404. Consequence: every filename you probe by hand comes back `200` and *looks alive*. On Lazy Admin 2 this made me spray dozens of guesses (`/upload.cfm`, `/gallery/upload.cfm`, `/creategallery.cfm`, `/admin/gallery.cfm`) that were all 404s-dressed-as-200, wasting 30+ min. Rules:
- **200 ≠ exists on ColdFusion.** The real existence test is the *body*: a form/real page vs a `TemplateNotFoundException` stack trace. Grep the body for `TemplateNotFoundException` to auto-classify.
- **When a tool is clearly planted** (a sample artifact exists and you must produce a sibling — `latgallery.html` → `yourteam.html`), **fuzz the directory with a wordlist** (`feroxbuster -u BASE/admin/`, raft-*-files), filtering by response *content/length*, not status. Do NOT autocomplete endpoint names from memory — the planted file (`/admin/file_upload.cfm`) is usually one `/admin/` fuzz away, not a name you'll guess.
- IIS also 403s certain planted-but-blocked paths (FCKeditor connectors were `browser.html`=200 but `connectors/cfm/upload.cfm`=403 at the web-server layer). A 403 there is a rabbit hole, not the intended path — keep fuzzing for the app's own endpoint.

## An error page AFTER a side effect does not mean the side effect failed
`/admin/file_upload.cfm` threw `Variable RECORDID is undefined` (a 200 body that reads like a crash) — but the `cffile` write executes at line ~20, *before* the code that dereferences `RecordId` at line 22. The file was written; only the post-write rendering blew up. **Never judge a write/upload by the POST's status or body — verify by GETting the artifact.** Also: that same Plesk/IIS/CF error page leaked the absolute webroot (`C:\inetpub\vhosts\<site>\httpdocs\`), which is exactly what you'd need for `INTO OUTFILE` or dropping a `.cfm` shell at a known path.

## Node Query Arrays Make String Guards Lie
In Next/Node APIs, duplicate params can turn a scalar into an Array. If source does `regex.test(query.id)` and then `query.id.includes("/")`, remember those are different coercion worlds: regex stringifies the array, while `Array.includes` checks exact elements. A multiline regex like `/^[0-9]+$/m` is especially fragile because `["1\n", "../../flag"]` stringifies to a value with a numeric line. If a file path later appends `.png` and slices a fixed length, stop guessing and model `path.join(...).slice(...)` exactly.

## robots.txt Disallow Can Be the Challenge Route
For blackbox web CTFs, fetch `/robots.txt` before spending time on forms, cookies, or framework fingerprints. A `Disallow:` entry is not access control; it is often a breadcrumb to an unlinked flag route. Follow each disallowed path and regex the body for the event flag format before deeper exploitation.

## Blind fetchers can be pwn transport with a web bug: two-fetch title TOCTOU
If a raw socket service asks for a `host`, then prints a fetched page title, treat it like a **blind web fetcher wrapped in a pwn interface**. The important question is not "is this pwn or web?" but **does it fetch twice, validate once, and use the second value later?**

Common winning shape:
- fetch 1: read `<title>`, print `validating title: ...`, run a delay/animation/check
- validate the first title
- fetch 2: read the title again and pass the fresh value into a sink (`printf(fresh)`, template render, log format, command, parser)

That is a TOCTOU primitive: **checked data != used data**. For title-based services, the fastest loop is:
- serve a safe title first (`SAFEPAGE`) so validation passes
- swap during the delay to the real payload (`%14$p|%15$p|...` for a format-string sink, or another sink-specific payload)
- make the responder path-stable so request 1 and request 2 can return different titles without restarting infra

Workflow rule:
- when the service is blind, first prove the fetch cadence with a callback host and a request log
- identify whether request 2 is just a plain client fetch or a renderer/browser
- if both requests use the same simple fetcher, stop chasing JS execution and pivot to **server-side sink abuse in the second title/body**

This exact pattern solved Scriptsorcerers `FaaS`: request 1 returned a safe title, request 2 returned a format string, and the unchecked second title was printed directly, leaking stack words that decoded to the flag.
