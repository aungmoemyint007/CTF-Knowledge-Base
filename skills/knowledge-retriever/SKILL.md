---
name: knowledge-retriever
description: Retrieve relevant local knowledge for authorized CTF and box-machine work. Use when stuck, choosing a technique, matching a service to known attacks, recalling payloads, searching solve logs, or deciding whether to load crypto-ctf, pwn-ctf, rev-ctf, web-ctf, box-machine-ctf, or role-specific references.
---

# Knowledge Retriever

Find the smallest useful memory before inventing a new path.

## Search Order

1. Current machine notes and raw evidence.
2. The relevant role skill.
3. Existing `*-ctf` skills and solve logs.
4. Local scripts and references.
5. Official documentation or primary sources when tooling behavior is version-sensitive.

## Retrieval Queries

Search by concrete signals:

- Service and version: `Werkzeug 3.1`, `Samba signing`, `OpenSSH forced command`.
- Error string: exact database, framework, or compiler error.
- Primitive: `SSRF redirect`, `tcache 2.35`, `ASREP`, `sudo wildcard`.
- Library exploit: `pdfminer CMap pickle`, `torch.load checkpoint`, `MONAI trainer`, `esm.sh path traversal`.
- Artifact type: `pcap cookie`, `KeePass`, `JWT kid`, `sqlite hidden`.
- Symptom: `403 but curl local`, `Nmap filtered`, `shell no tty`.

## Output

Return:

```text
matched lesson:
why it applies:
source skill/file:
suggested next action:
confidence:
```

Do not load large references wholesale when a grep or filename match is enough.
