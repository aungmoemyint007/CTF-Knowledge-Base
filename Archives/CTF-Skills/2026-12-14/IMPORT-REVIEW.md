# CTF-only skills: first reviewed import batch

Archived third-party Markdown for authorized CTF challenge work only. Not automatically installed or executed. Preserve existing skills and inspect instructions before any future use. Source snapshots and full original licenses are retained per independent collection.

## Sources included

- [NUSGreyhats/ctf-agent-workstation](https://github.com/NUSGreyhats/ctf-agent-workstation/tree/129a7902b0241c20469f21ea544b6973d995556b): GPL-3.0; five skill definitions and one supporting reference. See its SOURCE-REVIEW.md for blob hashes and cautions.
- [ljagiello/ctf-skills/ctf-writeup/SKILL.md](https://github.com/ljagiello/ctf-skills/blob/dc851bc2769c118bc3445fc002ea0c7bc002d3e7/ctf-writeup/SKILL.md): MIT; upstream skill blob b3a8a9ba2be7c3e7a370ed02ed22880bac3dce5b, license blob 96d0f881510d00370d543c83b56447c8405b3b19.
- [nvtruongops/CTF-Agent/.agents/skills/ctf-solve-report/SKILL.md](https://github.com/nvtruongops/CTF-Agent/blob/6a4ebde4e6883dad9b8b7f97aa191ccf01088938/.agents/skills/ctf-solve-report/SKILL.md): MIT; upstream skill blob 29fa36d5ded571977766ae903be6ef6e9170d9a6, license blob a50aae67aef4f8f4ac0ac63ff7087074586852d4.

## Review scope

Exact Git blob deduplication against the existing main tree (ad6c64e68882a7043885fea215b28e272b85c9c8), PR #44 (efefc261bfe320a81eb9599d7b9ac81db0404c4d), and the first import tree. This does not establish semantic uniqueness. Metadata shape and selected prompt-injection, download-to-shell, destructive command, apparent secret, security-disable, and external-upload patterns checked. Reporting skills instruct local file creation; write only with user approval and avoid scanning or publishing unrelated secrets. Forensics skills may involve privileged mounting, sensitive artifact analysis and package installation; keep originals read-only, isolate tools, and restrict access to challenge-supplied materials. No command, tool installation, or script was executed. This is static screening, not a comprehensive security audit or runtime validation.

## Deferred or excluded

- nonoleekr/CTF-Agent, cyber673/clankerctf: no applicable repository license located.
- not-narleeek/SKILLS: licenses found only for unrelated components; no CTF redistribution license established.
- naravid19/claude-ctf-skills, D0R07HY/Dorothy-Skill, farukerdem34/open-ctf-agent: overlapping upstream category layouts; variants not fully deduplicated or reviewed.
- Trail of Bits: general security audit collection, outside this narrowly selected CTF batch.
- ljagiello/ctf-skills cryptography and other categories: larger batch exceeded connector call limit; defer until full reference sets can be reviewed. Similar-search has an external service/script dependency.
- nvtruongops/CTF-Agent retrospective: workflow dependency deferred.
- AWS, DevOps, general programming, executable scripts, and unrelated penetration-testing skills excluded.

