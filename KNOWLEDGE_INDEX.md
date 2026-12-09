# Knowledge index

## Challenge entries and verification status
| Category | Challenge / Technique | Evidence status | Platform status | Solver |
| --- | --- | --- | --- | --- |
| Forensics | [CAN Bus — UDS/ISO-TP firmware, ZLIB, embedded ZIP](Forensics/CAN-Bus-UDS-Firmware-Recovery.md) | Evidence-verified from recovered firmware and supplied archive; complete CAN reassembly not independently reproduced | Not submitted / unknown | [Firmware verifier](Solver-Scripts/verify_can_firmware.py) |
| Cryptography | [Nested Base64 — 30 layers](Cryptography/Nested-Base64-30-Layers.md) | Prior session reported local decoding and round-trip verification; re-run on original for independent confirmation | Not submitted / unknown | [Decoder](Solver-Scripts/solve_nested_base64.py) |
| Cryptography | [Mixed Base32/Base64](Cryptography/Mixed-Base32-Base64.md) | Locally decoded and round-trip verified | Unknown | [Solver](Solver-Scripts/solve_mixed_base.py) |
| Cryptography | [LCG — multi-prime RSA](Cryptography/LCG-Multi-Prime-RSA.md) | Eight factors match N; ciphertext round-trip verified | Unknown | [Solver](Solver-Scripts/lcg_rsa_solver.py) |

Add links to category entries after each solved challenge, including technique, prerequisites and verification status. Preserve existing entries and distinguish independently verified outcomes from reported methods.

## Imported reference lessons (not independently verified)
See [reference catalog](Setup/CTF-Reference-Catalog.md) for six UIT Wisdoms category notes and source limitations. See [learning workflow](Setup/CTF-Learning-Workflow.md) for entry and verification rules.

## Reported challenge solutions (not independently reproduced)
- Forensics: [Message In A Bottle](Forensics/Message-In-A-Bottle.md) — audio spectrogram, Steghide, PNG blue-channel LSB; platform acceptance reported by source; originals unavailable.
