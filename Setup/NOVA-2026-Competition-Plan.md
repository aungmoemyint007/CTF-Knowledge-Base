# NOVA CTF 2026 — competition runbook
Date: 2026-12-26 (user supplied). Team: four. AI permitted per user; confirm organizer restrictions, format, venue, start/end time, categories, scoring, network scope and publication rules before competition. No official rules independently verified.

## Training plan (six hours/day nominal; 108 hours)
Daily: 1h review, 3h authorized practice, 1h timed challenge, 1h evidence and lessons. Adjust around university obligations, especially Dec 17–18 bootcamp; use lighter sessions and do not sacrifice sleep.
| Date | Practice | Exit criterion |
|---|---|---|
| Dec 8 | Inventory, backups, Python venv, HTTP/DNS/TCP | Restore VM and parse local capture |
| Dec 9 | Burp, browser proxy, offline references, Qwen optional | Replay request in local lab; verify tools |
| Dec 10 | Web access control and sessions | Explain and reproduce lab issue |
| Dec 11 | Web input handling and SQLi | Solve authorized lab and document evidence |
| Dec 12 | XSS and template handling | Identify trust boundaries in lab |
| Dec 13 | Mixed web timed practice | Two reproducible solutions or documented blockers |
| Dec 14 | Encodings, XOR | Round-trip verify |
| Dec 15 | RSA fundamentals and weak parameters | Verify recovered plaintext |
| Dec 16 | AES modes and known plaintext | Test synthetic fixture |
| Dec 17 | PCAP and DNS/HTTP triage | Extract evidence from local capture |
| Dec 18 | File signatures and metadata | Recover synthetic file |
| Dec 19 | Archives, stego, memory triage | Record hashes and reproducible result |
| Dec 20 | Ghidra, strings, control flow | Explain local flag checker |
| Dec 21 | Assembly and constraints | Verify local solver |
| Dec 22 | Pwn basics, mitigations, debugger | Inspect toy binary safely |
| Dec 23 | OSINT and Misc | Solve public or synthetic tasks within rules |
| Dec 24 | Six-hour team mock | Track score, time-to-first-solve, verification and handoffs |
| Dec 25 | Final review, backups, rest | All critical checks pass; no risky upgrades |

## Team assignments (proposed, confirm with team)
A: Forensics/Crypto, evidence lead; B: Web/OSINT; C: Crypto/Misc; D: Reverse/Pwn. Choose captain and backup submitter before start. Rotate stalled tasks after 25 minutes without new evidence; avoid duplicate work. If Jeopardy, prioritize easy points and parallel work. If attack-defense, use organizer-specific rules and separate defensive service ownership; do not assume Jeopardy procedures apply.

## Equipment readiness
User checklist reported Kali VM, snapshot, crypto libraries, forensics tools, Ghidra/GDB/checksec, knowledge base, roles, mock practice and AI rules checked. Re-test on competition hardware. Outstanding: Python environment, Qwen/Ollama, charger/network backup, Burp, browser proxy, CyberChef, HTTP practice and pwntools (eight items). Qwen optional; manual second opinion only. Verify versions and offline access; never install unreviewed scripts. Keep original artifacts read-only and hash them. Avoid public exposure of local model service.

## Competition workspace
Use existing [AGENTS](../AGENTS.md), [knowledge index](../KNOWLEDGE_INDEX.md), [learning workflow](CTF-Learning-Workflow.md), [reference catalog](CTF-Reference-Catalog.md), and [knowledge template](../Templates/knowledge-entry.md). Multi-AI runbook is proposed in PR #39, not assumed merged.
Local folders per challenge: originals/, work/, evidence/, solver/, notes/. Track challenge ID, category, points, owner, status, time, hypotheses, commands/results, failed attempts, next step, flag verification and submission confirmation. Keep live flags and restricted artifacts local.
Independent AI analysis: send sanitized brief separately to ChatGPT and Qwen only if rules permit; compare evidence, not confidence. If secondary unavailable, mark pending. Never invent outputs. Verify candidate via challenge logic or reproducible evidence; platform accepted only on confirmed submission. Use bounded scripts and synthetic tests. Record English and Burmese summaries after each challenge.
PR-only publication: check duplicates and rules, branch from main, preserve files, add sanitized entries/solvers, update index with SHA-aware changes, inspect diff and read back, open PR; no merge or direct main writes. Defer publication until permitted. Reuse existing Daily CTF Learning schedule; no duplicate automation.
Audit: review solver inputs, dependency versions, secrets, subprocesses, timeouts and archive limits; run authorized scans when available, record actual results. No scan executed by this runbook.

## Competition day
T-60 min: power, network, VM, tools, account access, organizer rules. T-15: roles, tracker, time sync, authorized scope. Start: classify tasks, claim owners, prioritize quick wins if Jeopardy. Every 30 min: review blockers and reassign. Final 30 min: verify and submit outstanding flags, check scoreboard, avoid risky changes. After: confirm results, record lessons and permitted PRs.
