# Knowledge index

## Challenge entries and verification status
| Category | Challenge / Technique | Evidence status | Platform status | Solver |
| --- | --- | --- | --- | --- |
| Web3 | [Gas Mirage — EVM memory expansion and gas accounting](Web3/Gas-Mirage.md) | Local opcode replay verified inner RETURN, flag log and outer STOP | Unknown | [Solver](Solver-Scripts/gas_mirage_solver.py) |
| Forensics | [CAN Bus — UDS/ISO-TP firmware, ZLIB, embedded ZIP](Forensics/CAN-Bus-UDS-Firmware-Recovery.md) | Evidence-verified from recovered firmware and supplied archive; complete CAN reassembly not independently reproduced | Not submitted / unknown | [Firmware verifier](Solver-Scripts/verify_can_firmware.py) |
| Cryptography | [Nested Base64 — 30 layers](Cryptography/Nested-Base64-30-Layers.md) | Prior session reported local decoding and round-trip verification; re-run on original for independent confirmation | Not submitted / unknown | [Decoder](Solver-Scripts/solve_nested_base64.py) |
| Cryptography | [Mixed Base32/Base64](Cryptography/Mixed-Base32-Base64.md) | Locally decoded and round-trip verified | Unknown | [Solver](Solver-Scripts/solve_mixed_base.py) |
| Cryptography | [LCG — multi-prime RSA](Cryptography/LCG-Multi-Prime-RSA.md) | Eight factors match N; ciphertext round-trip verified | Unknown | [Solver](Solver-Scripts/lcg_rsa_solver.py) |

| Cryptography / Reverse Engineering | [niteCTF 2026 — Monolith](Cryptography/niteCTF-2026-Monolith.md) | 44/44 leaked nibbles matched; regenerated decompressed world identical; independently rerun | Not submitted / unknown | [Solver](Solver-Scripts/monolith_solver.py) |

Add links to category entries after each solved challenge, including technique, prerequisites and verification status. Preserve existing entries and distinguish independently verified outcomes from reported methods.

## Imported reference lessons (not independently verified)
See [reference catalog](Setup/CTF-Reference-Catalog.md) for six UIT Wisdoms category notes and source limitations. See [learning workflow](Setup/CTF-Learning-Workflow.md) for entry and verification rules.

## Reported challenge solutions (not independently reproduced)
- Forensics: [Message In A Bottle](Forensics/Message-In-A-Bottle.md) — audio spectrogram, Steghide, PNG blue-channel LSB; platform acceptance reported by source; originals unavailable.

## Additional main-branch entries and recovered notes
- [ONLY HUMAN](DFIR/only-human/ONLY-HUMAN.md) — prior extraction reported; platform acceptance pending; revised wrapper not independently executed.
- [ZIP EOCD triage](learning/2026-11-30-zip-eocd.md) — reference exercise, no recovered flag.
- [TUCTF Crumb Trail](Cryptography/TUCTF-Crumb-Trail.md) — recorded vectors independently reproduced in this audit; original files not re-opened; platform unknown. [Verifier](Solver-Scripts/verify_crumb_trail.py).
- [TUCTF Ordering](Forensics/TUCTF-Ordering.md) — reported DNS reconstruction; original capture unavailable; platform unknown.
- [TUCTF Dangling Flags](Forensics/TUCTF-Dangling-Flags-Recovery.md) — conflicting prior descriptions; unresolved attribution, not independently reproduced.

## Pending pull request inventory (audit snapshot, 2026-12-10)
These links point to pull requests, not main-branch files. A PR's presence does not mean the flag or solver is verified. Fresh execution is outstanding unless explicitly recorded above. Keep drafts and conflicting changes separate until reviewed.

| PR | Category | Entry | Status |
| --- | --- | --- | --- |
| [#5](https://github.com/aungmoemyint007/CTF-Knowledge-Base/pull/5) | OSINT | Add CERT UP OSINT certificate transparency reference | Unverified candidate |
| [#6](https://github.com/aungmoemyint007/CTF-Knowledge-Base/pull/6) | Forensics / mixed | Add verified PNG chunk CRC synthetic lab | Prior synthetic fixture; no platform |
| [#8](https://github.com/aungmoemyint007/CTF-Knowledge-Base/pull/8) | Reverse Engineering | Reverse: PHANTOM THREAD static extraction and knowledge | Prior static extraction; platform pending; draft |
| [#9](https://github.com/aungmoemyint007/CTF-Knowledge-Base/pull/9) | Reverse Engineering | Reverse: PUPPETEER confirmed flag and decoy validation lessons | User-reported platform acceptance; wrapper untested; draft |
| [#10](https://github.com/aungmoemyint007/CTF-Knowledge-Base/pull/10) | Reverse Engineering | Reverse: BONE MACHINE candidate and VM analysis | Reported candidate; draft |
| [#11](https://github.com/aungmoemyint007/CTF-Knowledge-Base/pull/11) | Reverse Engineering | Reverse: SIGNAL FIRE signal-driven validation | Prior static extraction; platform pending; draft |
| [#12](https://github.com/aungmoemyint007/CTF-Knowledge-Base/pull/12) | Reverse Engineering | Reverse: LANTERN SIGNALS parent-child validation | Prior static extraction; platform pending; draft |
| [#13](https://github.com/aungmoemyint007/CTF-Knowledge-Base/pull/13) | Reverse Engineering | Reverse: GRAVE DIGGER TracerPid-dependent validation | Prior static extraction; platform pending; draft |
| [#15](https://github.com/aungmoemyint007/CTF-Knowledge-Base/pull/15) | Cryptography | Add Faulty Archive RSA shared-prime knowledge | Prior evidence or candidate; fresh reproduction pending |
| [#16](https://github.com/aungmoemyint007/CTF-Knowledge-Base/pull/16) | Forensics / mixed | Add HVM Blind Paste and The ER Card solvers and write-ups | Prior evidence or candidate; fresh reproduction pending |
| [#17](https://github.com/aungmoemyint007/CTF-Knowledge-Base/pull/17) | Forensics / mixed | Forensics: reconstruct small-pieces HTTP fragments | Prior evidence or candidate; fresh reproduction pending |
| [#18](https://github.com/aungmoemyint007/CTF-Knowledge-Base/pull/18) | Forensics / mixed | Document owl-in-the-room-tone audio FSK recovery | Prior evidence or candidate; fresh reproduction pending |
| [#19](https://github.com/aungmoemyint007/CTF-Knowledge-Base/pull/19) | Cryptography | Add Hash Mismatch known-plaintext XOR solver and notes | Prior evidence or candidate; fresh reproduction pending |
| [#20](https://github.com/aungmoemyint007/CTF-Knowledge-Base/pull/20) | Forensics / mixed | Add invented-word WAV sample LSB solver and write-up | Prior evidence or candidate; fresh reproduction pending |
| [#21](https://github.com/aungmoemyint007/CTF-Knowledge-Base/pull/21) | Forensics / mixed | Add Resurrection Bug Git recovery solver and notes | Prior evidence or candidate; fresh reproduction pending |
| [#22](https://github.com/aungmoemyint007/CTF-Knowledge-Base/pull/22) | Forensics / mixed | Add breakroom-posters sparse blue LSB solver and notes | Prior evidence or candidate; fresh reproduction pending |
| [#23](https://github.com/aungmoemyint007/CTF-Knowledge-Base/pull/23) | Forensics / mixed | Add Ghostlog binary forensics solver and evidence | Prior evidence or candidate; fresh reproduction pending |
| [#24](https://github.com/aungmoemyint007/CTF-Knowledge-Base/pull/24) | Forensics / mixed | Add spoiled-run sample solver and document conflicting submission formats | Prior evidence or candidate; fresh reproduction pending |
| [#25](https://github.com/aungmoemyint007/CTF-Knowledge-Base/pull/25) | Cryptography | Add LA CTF one-more-time-pad solver and partial-period notes | Prior evidence or candidate; fresh reproduction pending |
| [#26](https://github.com/aungmoemyint007/CTF-Knowledge-Base/pull/26) | Cryptography | Document budget-bag singular curve recovery | Prior evidence or candidate; fresh reproduction pending |
| [#27](https://github.com/aungmoemyint007/CTF-Knowledge-Base/pull/27) | Cryptography | Add Selamat pagi substitution solver and notes | Prior evidence or candidate; fresh reproduction pending |
| [#28](https://github.com/aungmoemyint007/CTF-Knowledge-Base/pull/28) | Cryptography | Add too-loud-to-yap plaintext autokey solver and notes | Prior evidence or candidate; fresh reproduction pending |
| [#29](https://github.com/aungmoemyint007/CTF-Knowledge-Base/pull/29) | Cryptography | Recover periodic substitutions in not-so-lazy-trigrams | Prior evidence or candidate; fresh reproduction pending |
| [#30](https://github.com/aungmoemyint007/CTF-Knowledge-Base/pull/30) | Cryptography | Add spreading-secrets polynomial solver and share verifier | Prior evidence or candidate; fresh reproduction pending |
| [#31](https://github.com/aungmoemyint007/CTF-Knowledge-Base/pull/31) | Cryptography | Add the-clock smooth discrete log solver and notes | Prior evidence or candidate; fresh reproduction pending |
| [#32](https://github.com/aungmoemyint007/CTF-Knowledge-Base/pull/32) | Cryptography | Add verified Vigenère known-plaintext technique | Prior evidence or candidate; fresh reproduction pending |
| [#33](https://github.com/aungmoemyint007/CTF-Knowledge-Base/pull/33) | Cryptography | Add very-hot close-prime RSA technique | Prior evidence or candidate; fresh reproduction pending |
| [#34](https://github.com/aungmoemyint007/CTF-Knowledge-Base/pull/34) | Cryptography | Add big e RSA common modulus technique | Prior evidence or candidate; fresh reproduction pending |
| [#35](https://github.com/aungmoemyint007/CTF-Knowledge-Base/pull/35) | Misc | Add 24-static-gates constrained shortest path knowledge | Prior evidence or candidate; fresh reproduction pending |
| [#36](https://github.com/aungmoemyint007/CTF-Knowledge-Base/pull/36) | Forensics / mixed | Add Audited Blend decimal precision steganography technique | Prior evidence or candidate; fresh reproduction pending |
| [#37](https://github.com/aungmoemyint007/CTF-Knowledge-Base/pull/37) | Forensics / mixed | Add CATS EXIF UserComment recovery technique | Prior evidence or candidate; fresh reproduction pending |
| [#39](https://github.com/aungmoemyint007/CTF-Knowledge-Base/pull/39) | Workspace | Add multi-AI CTF workspace configuration | Runbook, no challenge result; draft |
| [#40](https://github.com/aungmoemyint007/CTF-Knowledge-Base/pull/40) | Workspace | Prepare NOVA CTF 2026 competition workspace | Runbook, no challenge result; draft |

## Audit record
PRs #1–4 and #14 merged during this audit. PR #38 was independently observed already merged. PR #2 streaming inspection passed seven synthetic size/hash/header tests; PR #3 explicit mixed-base check passed four tests (normal and optimized Python; canonical and noncanonical padding). This is not a full repository security audit. The pending inventory was reviewed at changed-file and verification-summary level; original artifacts and full executable test coverage remain outstanding. Shared index edits must be reconciled additively before further merges. Never infer platform acceptance from a flag format or round trip alone.
