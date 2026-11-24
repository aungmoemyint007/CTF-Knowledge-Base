# Nested Base64 — 30 Layers (ucsyctf)

- **Challenge:** Nested Base64 (official title unknown)
- **Category / difficulty:** Cryptography (encoding) / Easy (estimated)
- **Authorization / restrictions:** User-supplied authorized CTF input; private knowledge base
- **Original artifact:** `Pasted text.txt` (216,716 bytes). Raw challenge data not committed.

## Initial observations and detection patterns
- Long ASCII string using the Base64 alphabet; begins `Vm0wd2Qy...`.
- Repeating `Vm0wd2...` can indicate Base64-of-Base64 text; it is not a unique or definitive signature.
- Intermediate layers continue to look like Base64 after one decode.
- Output shrinks by roughly one quarter per layer.

## Root concept
Base64 is reversible encoding, not encryption. Repeated Base64 encoding can be undone by strictly decoding in a bounded loop until a flag or terminal non-Base64 output appears.

## Successful methodology and commands
```bash
file 'Pasted text.txt'
wc -c 'Pasted text.txt'
python3 Solver-Scripts/solve_nested_base64.py 'Pasted text.txt'
```
Use strict `base64.b64decode(..., validate=True)`; record each layer and stop when the decoded bytes no longer form a valid Base64 string. Bound the iteration count, check final flag format and verify by re-encoding the extracted output exactly 30 times to compare with the input.

## Recovered flag and verification
- **Reported candidate:** `ucsyctf{10_20_30_h0w_many_y0u_want?}`
- **Reported decoding:** 30 Base64 layers; final payload 36 bytes.
- **Evidence status:** Prior session reported local decoding and round-trip match, but this repository write does not independently reproduce those results. Re-run the linked solver against the original file to verify.
- **Platform acceptance:** Not known.

## Failed approaches and missed clues
- Stopping after a single Base64 decode misses deeper encodings.
- Blindly accepting any valid Base64 output as a flag produces false positives.
- A decoder that catches exceptions without explaining why it stopped can hide truncated/invalid inputs.
- Overly permissive Base64 parsing can silently ignore non-Base64 characters.

## Reusable lessons
When repeated Base64 encoding is suspected, use strict bounded recursion with progress logging, terminal format checks, and reversible round-trip assertions. If output instead becomes compressed bytes or another file type, pivot to magic-byte inspection; do not force text decoding.

## Solver
[solve_nested_base64.py](../Solver-Scripts/solve_nested_base64.py) (pure Python standard library)

## Related techniques
Multi-layer encodings, padding validation, ASCII-safe transport, magic-byte detection, reversible transformation verification.
