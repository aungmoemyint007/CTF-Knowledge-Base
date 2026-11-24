---
name: box-machine-ctf
description: Coordinate authorized box-machine CTF solving for HackTheBox, TryHackMe, VulnHub, Proving Grounds, internal labs, or similar targets. Use when the user gives an IP, VPN/lab target, machine name, port scan, foothold, flags, or asks to play/solve a box. Routes work across recon, web/API, Linux, Windows/AD, artifact analysis, exploit validation, reporting, knowledge retrieval, and the existing crypto-ctf, pwn-ctf, rev-ctf, and web-ctf skills. After EVERY solve, save the canonical notes/writeup and bank reusable lessons into solve logs or the relevant specialist skill references/playbooks/scripts.
---

# Box Machine CTF

Coordinate authorized machine solves from first packet to final notes.

## Scope

Work only on CTF/lab targets, the user's own systems, or explicitly authorized engagements. If a target looks like a live third-party system without authorization, pause and ask for scope confirmation.

## Operating Loop

1. Define target, scope, VPN/interface, known credentials, and flag goals.
2. Start a machine folder under the current challenge workspace and store raw evidence.
3. Route work to the smallest relevant role skill:
   - `box-recon`: discovery, service mapping, attack surface.
   - `box-web-api`: web app/API exploitation.
   - `box-linux`: Linux foothold and privilege escalation.
   - `box-windows-ad`: SMB, LDAP, Kerberos, Windows, AD.
   - `artifact-analyst`: downloaded files, archives, configs, binaries, pcaps.
   - `exploit-validator`: prove exploitability before relying on a claim.
   - `box-reporter`: final notes, chains, findings, remediation-style summary.
   - `knowledge-retriever`: pull local lessons from CTF skills and solve logs.
   - Existing `web-ctf`, `pwn-ctf`, `rev-ctf`, `crypto-ctf`: use when the box contains a classic category challenge.
4. Use `tool-broker-evidence` before running tool-heavy actions.
5. After each phase, write normalized facts: host, port, service, version, credential, file, vulnerability, exploit result, next hypothesis.
6. Prefer one clean solve path over scattered manual probes. Keep commands reproducible.

## Evidence Rules

- Store raw command output before summarizing.
- Preserve exact commands, target, timestamp, and working directory.
- Do not treat scanner output as truth until validated by a focused probe.
- Separate facts from hypotheses.
- Keep secrets out of skill files and reports unless the user explicitly asks for a credential inventory.

## Phase Checklist

- Recon complete: full TCP scan, targeted UDP when useful, service banners, web routes, default creds, DNS/hosts notes.
- Foothold candidate named: one sentence explaining the trust boundary or bug.
- Exploit validated: exact input, exact output, access gained, repeatable command.
- Worker/watchers considered: if an upload is accepted but no instant effect appears, identify whether a background worker polls uploads and wait on its cadence before discarding the path.
- Post-exploitation complete: user flag, local creds, processes, config, network, sudo/SUID/caps/cron/services.
- Privilege escalation validated: proof of identity and flag access.
- Report complete: attack chain, evidence, flags, cleanup notes, lessons.

## Solve archive (MANDATORY)

Every completed machine needs both concise notes and a detailed `writeup.md`. Treat the writeup as the full attack narrative that ties together recon, foothold, escalation, flags, and the reusable lesson.

Minimum writeup shape:

1. `Summary` — target, initial access vector, privilege-escalation path, and flags.
2. `Recon` — the service map and the one lead that actually mattered.
3. `Foothold` — the exact bug, trust boundary, or credential path that produced user access.
4. `Post-exploitation` — key local findings that shaped the next step.
5. `Privilege escalation` — the shortest honest explanation of the root/system path.
6. `Artifacts and proof` — hashes, files, credentials, callbacks, or commands that made the chain reproducible.
7. `Lessons learned` — reusable machine patterns and time-sinks.

If a specialist skill (`web-ctf`, `pwn-ctf`, `rev-ctf`, `crypto-ctf`) solved one phase, reference its canonical solver/writeup instead of duplicating the whole exploit, but still explain how that phase fit into the end-to-end machine chain.

## Bank the lesson (MANDATORY)

Every finished machine should grow the skill knowledge, not just close the box.

1. Append or update the machine's canonical notes with the final chain, flags, artifacts, and the single biggest time-sink.
2. Save the detailed `writeup.md` next to the machine notes.
3. Fold each reusable lesson into the smallest correct home:
   - general recon or workflow footgun -> `box-machine-ctf` notes/workflow guidance
   - service-specific web bug -> `web-ctf`
   - binary exploit lesson -> `pwn-ctf`
   - reverse-engineering lesson -> `rev-ctf`
   - crypto lesson -> `crypto-ctf`
   - post-exploitation or privilege-escalation pattern -> `box-linux`, `box-windows-ad`, or `artifact-analyst`
4. If a helper script or workflow was clumsy, fix the script instead of only describing the pain in prose.

Rule: the machine writeup records the chain; the skill bank records the reusable pattern.

## Bedside Pattern

If a machine looks like HTB Bedside, route quickly:

```text
Apache vhost -> research upload portal -> pdfminer.six CMap pickle RCE
-> datawrangler container -> /datastore checkpoint plant
-> developer SSH key / user flag via localhost esm.sh LFI
-> sudo MONAI trainer -> poisoned PyTorch checkpoint -> root
```

Important lesson: a container foothold does not always need an interactive shell. If the service account can write to a shared datastore consumed by a privileged host process, plant the next-stage artifact and validate by callback or by reading the resulting flag over SSH.

## Kali Defaults

When working in Kali WSL, use `kali-wsl-python` and its preferred command shape. Prefer project-local notes and scripts. Do not store sudo passwords in files.
