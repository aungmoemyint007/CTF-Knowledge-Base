# too-loud-to-yap

LA CTF 2025 by red dust, ACM at UCLA (MIT per prompt). Cryptography, 100 points.

Input SHA-256 `332073bef5e4ac3d9809353e1f421a156121b1c91e79867d32811460e6079c84`

Run `python Solver-Scripts/la_autokey.py ct.txt` with Python 3 to print the unique flag.

## Recognize plaintext autokey

The opening shout gives five known plaintext letters. A is zero, so LACTF directly reveals the initial shifts. The clue about autos suggests autokey. The next five letters remain readable because the opening zeros now supply the shifts. The following shout exposes HERES, the preceding five plaintext letters. A fixed repeating seed would miss this behavior.

Subtract shifts modulo 26 and append each recovered letter to the key stream. Preserve case. Skip punctuation, underscores and whitespace without advancing the stream. Keep the shouts during decoding or later shifts lose alignment.

## Verification

The complete story reads coherently, repeated uppercase groups decode to shouts and the quoted token matches the story. Re-encryption reproduces the entire ciphertext. This consistency check alone cannot identify the correct seed. Platform acceptance unknown.
