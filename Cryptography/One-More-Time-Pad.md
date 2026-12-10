# one-more-time-pad

LA CTF 2023 by freed, ACM at UCLA (MIT per prompt). Authorized cryptography practice, 100 points. Original handout and key omitted.

SHA-256 `7735bc775c0e6a6f2dee2fb77a47e8aac37e024385b30295b26a3fab8d1eb357`

## Reproduce

Run `python Solver-Scripts/la_repeated_pad.py chall.py` with the supplied filename. The script reads literals without executing the challenge.

## Evidence and pitfalls

The requested key is the flag. Decode the commented ciphertext from hex and XOR with the aligned plaintext. Python cycle repeats the key. The resulting 56 bytes contain one complete 32-byte lactf token and its first 24 bytes again. Re-encrypting matches all 56 bytes. Platform acceptance unknown.

The initial search required two complete cycles and missed the answer. Allow partial repeats and check the entire ciphertext. Placeholder question marks are unreliable length hints. With only a short overlap, validate token syntax and seek additional evidence. A fresh uniform one-time pad avoids this periodic reuse, though known plaintext still reveals its corresponding pad bytes.
