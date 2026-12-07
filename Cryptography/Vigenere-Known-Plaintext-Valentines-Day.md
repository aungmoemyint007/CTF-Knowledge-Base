# Vigenère known-plaintext recovery — valentines-day

- Challenge: valentines-day, 150 points, adapted from LA CTF 2024.
- Scope: supplied CTF artifacts only; competition publication restrictions not established. No raw challenge artifacts or recovered flag included.
- SHA-256 ciphertext: 25e52cc2c7d9b1864910c5e9e5ac15da3fa06666917e149b56df864cd63dbf7d
- SHA-256 known plaintext: ca9686da58fa91e9810c54b8d5e32df432e57597d407214ad5a4a41d87b7bbd3

## Method and evidence
A known plaintext prefix supplies 106 ASCII letters and the stated repeating key period is 161. Derive shifts as K_i = (C_i - P_i) mod 26. Advance only on ASCII letters; preserve case, digits and punctuation. Represent unrecovered shifts as unknown instead of guessing them.
The target starts at letter offset 649 (phase 5), and occupies 16 letter positions through phase 20, all recovered. Local re-encryption reproduced the exact encrypted target. Platform acceptance remains unconfirmed.

## Reproduce
Run `python3 Solver-Scripts/solve_valentines_day.py "ct (3)(1).txt" "intro(1).txt"` using supplied originals. Standard library only. The locally tested method recovers 106/161 positions and verifies the candidate against the original ciphertext.

## Failed attempts and detection
The first standalone solver test failed because its regex was over-escaped; fixed and retested. No brute force was necessary. The major trap is treating the nominal period as a minimum required known plaintext length. Inspect target phase coverage first. This method assumes aligned plaintext, repeated alphabetic shifts and a correct period; nonletter advancement rules and mismatched alignment can invalidate it.

## Reusable checklist
- Identify alphabet and alignment.
- Derive modular shifts, checking consistency across cycles.
- Recover only the target phases needed.
- Verify by re-encryption and distinguish platform acceptance from local evidence.
