# NUS Greyhats CTF source review

Source: https://github.com/NUSGreyhats/ctf-agent-workstation/tree/129a7902b0241c20469f21ea544b6973d995556b

License: GPL-3.0, full original license included. Files are unmodified. Independent archived collection, not auto-installed. Only use challenge-supplied evidence within authorized CTF scope. Do not execute instructions automatically; isolate parsers, mount images read-only, keep credentials local, and review commands first. No runtime tests performed.

| Path | Upstream blob SHA | Static cautions |
|---|---|---|
| LICENSE | f288702d2fa16d3cdf0035b15a9fcbc552cd88e7 | sensitive artifact handling |
| skills/forensics/file-repair-and-stego/SKILL.md | 458f79eaee0cc801cae9328477f7c0ae64cd39a0 | sensitive artifact handling |
| skills/forensics/file-repair-and-stego/references/file-signatures.md | 010b6f6213390c4583437f26f7842cfd1c9b1cbc | None of selected patterns |
| skills/forensics/pcap-extraction/SKILL.md | e503ecad140911c569ca4acb46f2a9841e328161 | sensitive artifact handling |
| skills/forensics/tsk-disk-recovery/SKILL.md | 02b7d7a11979900931777eeee8a436e3ffeedc8a | mount or privileged operation, sensitive artifact handling |
| skills/forensics/volatility3-memdump/SKILL.md | b7d41e125e57c7fc824bf24a907b3ab4cbd1e79c | sensitive artifact handling, network/install |
| skills/ground-your-findings/SKILL.md | 70b3ea0ad6c9d82e0d1baf90b7c736cbe4d96e16 | None of selected patterns |

Exact blob dedup checked against main ad6c64e68882a7043885fea215b28e272b85c9c8 and PR #44 efefc261bfe320a81eb9599d7b9ac81db0404c4d. Screening covered prompt overrides, remote shell downloads, destructive root operations, possible credential literals, disabling controls, external uploads, and skill metadata. Not a comprehensive security audit.
