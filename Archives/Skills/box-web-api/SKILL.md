---
name: box-web-api
description: Analyze and exploit web applications and APIs in authorized box-machine CTFs. Use for HTTP services, login bypass, API abuse, SSRF, SQLi, SSTI, command injection, file upload, LFI/path traversal, deserialization, JWT/session issues, source review, endpoint fuzzing, and web footholds that lead to shell or secrets.
---

# Box Web/API

Find the server-side trust break and turn it into a reproducible foothold or secret read.

## First Pass

1. Read recon facts: ports, hostnames, tech stack, routes, auth state.
2. Check free leaks: source, `.git`, backups, comments, source maps, robots, debug pages.
3. If source is available, do whitebox first: read routes, config, Dockerfile, init SQL, and file permissions.
4. Map inputs to sinks: query, JSON, forms, uploads, headers, cookies, path segments.
5. Use differential probes to confirm behavior before building payloads.

## Bug Classes

- Read primitives: SQLi, LFI, IDOR, backup/source leak, exposed admin routes.
- Execute primitives: SSTI, command injection, deserialization, upload to executable path.
- Gate bypasses: auth logic, JWT, role checks, parser differentials, race, mass assignment.
- Pivot primitives: SSRF to loopback, internal admin, metadata, Redis, Docker API, service panels.

## Box-Specific Biases

- Prefer a shell only when file/env/DB read is insufficient.
- Check whether the flag filename is randomized. Randomized path usually means RCE or directory listing is needed.
- Treat proxy/front-end/back-end parser differences as high-value.
- Preserve cookies, CSRF tokens, redirects, and exact request bodies in the solve script.
- For upload portals, separate "upload succeeded" from "worker processed it." Background PDF/image/archive workers may poll every 30-90 seconds.

## pdfminer.six CMap Pickle Pattern

Use when a PDF upload portal advertises or leaks `pdfminer.six`, especially with archives or web-visible uploads.

- Vulnerable primitive: crafted PDF `/Encoding` points to an absolute CMap basename; pdfminer appends `.pickle.gz` and deserializes it.
- Correct path shape matters. If uploads are visible at `/uploads/name.pickle.gz`, infer the filesystem path from the vhost root, for example `/var/www/research.bedside.htb/uploads/name`.
- Build the pair with the same basename, such as `shell.pickle.gz` and a PDF whose CMap is `/var/www/research.bedside.htb/uploads/shell`.
- Return a valid CMap-ish dict from the pickle payload, for example `{"CODE2CID": {}, "IS_VERTICAL": False}`, so processing can continue far enough to avoid misleading crashes.
- Prefer Python standard library callbacks inside the pickle (`urllib.request`) because the service may not have `curl` or outbound shell tooling.
- Wait for the worker. A successful upload response may not execute until a poller processes the PDF.

Bedside-specific first stage:

```text
UPLOAD_CMAP = /var/www/research.bedside.htb/uploads/shell
upload shell.pickle.gz
verify http://research.bedside.htb/uploads/shell.pickle.gz is 200
upload shell.pdf
wait for planted callback
```

## Deliverable

Create or update a `solve.py` or request script that takes `BASE` as an argument when practical, prints the key result, and can be rerun after target reset.

Use existing `web-ctf` when the web task is a standalone CTF web challenge or needs its deeper payload references.
