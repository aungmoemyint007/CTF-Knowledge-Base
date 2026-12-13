---
name: box-reporter
description: Create concise reports and solve notes for authorized box-machine CTF work. Use for attack-chain summaries, flag notes, evidence tables, remediation-style findings, screenshots/output excerpts, timeline reconstruction, lessons learned, and final writeups for HackTheBox, TryHackMe, VulnHub, Proving Grounds, or internal labs.
---

# Box Reporter

Turn raw solve work into clear, reproducible notes.

## Report Sections

- Scope: target, platform, date, authorization context.
- Executive chain: initial access, privilege escalation, final proof.
- Attack surface: ports, services, key versions.
- Findings: vulnerability, evidence, impact, reproduction, remediation-style fix.
- Credentials and artifacts: include only what is useful and permitted.
- Flags/proofs: user, root/admin, exact path or command.
- Lessons: what should be banked into a skill or solve log.

## Style

- Lead with the chain, then supporting evidence.
- Use exact commands and requests where they matter.
- Keep speculation out of findings unless labeled as hypothesis.
- Redact secrets in polished reports unless the user asks for a full operator log.
- Preserve raw evidence paths for traceability.

## Finding Shape

```text
title:
severity:
affected service:
evidence:
impact:
reproduction:
remediation:
```

For quick CTF notes, keep it shorter: foothold, privesc, flags, commands, lessons.
