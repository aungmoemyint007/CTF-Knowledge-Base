# TUCTF 2026 — Crumb Trail
Category: cryptography / weak key derivation. Source: prior-session notes and recorded ciphertexts. Original ZIP, log and encrypted file not independently reopened in this audit.

## Evidence and reproducible result
The known plaintext is ASCII TESTTESTTESTTEST (16 bytes); recorded ciphertext is 0f04be8032d87f4b4084e12b2c82300c. Recorded flag ciphertext: a525aafbfeacf687ea53dea72b070011045fe1de04fafd45a48039c3a3c2b26b.
A prior note proposed PIN 482143. On 2026-12-10, the audit independently computed SHA-256 of the six ASCII digits, used its first 16 bytes as AES-128 ECB key, encrypted the known plaintext and matched all 16 ciphertext bytes. Decryption of the recorded flag ciphertext produced a TUCTF-format token with valid PKCS#7 padding (two 0x02 bytes). Original artifact provenance is reported, not freshly checked. Platform acceptance: unknown. Earlier notes conflicted over verification; the fresh byte-level check resolves the recorded-vector result, not scoreboard status.

## Method and lessons
Enumerate zero-padded six-digit PIN strings, derive the key via SHA-256 truncation, reject keys unless the full known ciphertext matches, then decrypt and strictly validate padding. Avoid relying on flag format alone. Earlier attempts tested raw numeric/MD5/SHA encodings, repeated keys, alternate AES modes and timestamp hypotheses without success. Prioritize a plausible derivation before expanding the key space. 
Reproduce with `python Solver-Scripts/verify_crumb_trail.py` after installing cryptography. This verifier checks the recorded vectors, not the original files. It does not claim fresh exhaustive search.
