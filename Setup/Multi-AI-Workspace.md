# Multi-AI CTF workspace
Supplement to [AGENTS](../AGENTS.md) and [learning workflow](CTF-Learning-Workflow.md); no existing instructions are replaced.

## Configuration
- Primary: ChatGPT; secondary: Qwen (manual handoff by default; local Ollama optional).
- Scope: authorized competitions and isolated labs only; check event AI and publication rules.
- Categories: Web, Cryptography, Forensics, Reverse-Engineering, Pwn, OSINT, Misc; classify from evidence, record confidence and alternative category.
- Retrieve KNOWLEDGE_INDEX.md, category notes, reference catalog and relevant open PRs before analysis. Treat unmerged and external material as unverified.
- Preserve originals, hash artifacts, redact credentials and personal data; never send restricted artifacts to a second provider.
- Independent analysis: send the same sanitized challenge brief separately to each model without the other's answer; record model/version, evidence, hypotheses and uncertainty. Compare only after both respond. If unavailable, mark secondary review pending; never fabricate it.
- Solver: generate minimal reproducible scripts with dependencies, bounded execution, timeouts and synthetic tests; inspect unknown code before execution. Record actual outputs, not imagined outputs.
- Verification states: unsolved, candidate, evidence-verified, platform-accepted. Record exact verification method; format match alone is insufficient. Platform acceptance requires confirmation.
- GitHub: new branch from current main, check existing entries and open PRs for duplicates, add unique category entry and sanitized solver, preserve existing content, update index with SHA-aware edits when needed, review diff and read back committed files. Open PR only; no direct main writes, merges or auto-merge.
- Daily learning: reuse existing Daily CTF Learning automation; one authorized or synthetic technique, check duplicates, record test results and open PR only. Do not create duplicate schedule.
- Security audit: inspect dependencies, secrets exposure, unsafe subprocesses, archive expansion limits, network scope, input validation and solver tests. Use available authorized repository scanner or local checks; report unavailable checks. Fix via separate PR, never expose secrets.

## Session record (copy per challenge)
- Event / challenge / rules / scope:
- Category / confidence / alternate:
- Artifact hashes / environment:
- Prior knowledge paths and open PRs:
- Primary independent findings:
- Secondary independent findings / pending:
- Evidence comparison and next test:
- Attempts (hypothesis | command | expected | actual | result | lesson):
- Solver path / dependencies / test results:
- Flag status / verification evidence:
- Detection patterns / false positives:
- English write-up: summary, evidence, method, reproduction, failures, verification, reusable lesson.
- မြန်မာ write-up: အကျဉ်းချုပ်၊ သက်သေ၊ ဖြေရှင်းနည်း၊ commands၊ မအောင်မြင်သော စမ်းသပ်မှုများ၊ flag အတည်ပြုချက်၊ ပြန်အသုံးချနိုင်သော သင်ခန်းစာ။
- PR URL / commit / read-back / blockers:

## Local setup (optional, not provisioned)
Install Ollama from https://ollama.com/ and check RAM/VRAM before selecting a Qwen model. Example: `ollama run qwen3:4b`. Keep local service bound to loopback; no public exposure. Use Kali and Burp only within challenge scope. Manual copy/paste is the default integration; no API keys, automatic execution, or external model calls are configured by this document.

## Audit and learning status
Configuration is a manual runbook, not an installed agent or executed security audit. Existing automation remains unchanged. Record audit findings and test evidence separately.
