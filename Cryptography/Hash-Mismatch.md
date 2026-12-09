# Hash Mismatch

[OpenPandora HVM](https://ctf.openpandora.tech/hvm/handout/hash-mismatch) · Cryptography · 100 points. Private practice notes. Team handout, key and flag omitted.

ZIP SHA-256 `e15b98bf8c737c8a241bb2b00c55096a81d5197111af4ecab69e6a45f3620273`

## Recover the period

XOR the first 12 ciphertext bytes with the exact ASCII header `# RECEIPT --`, preserving spaces. Keystream bytes 8–11 repeat bytes 0–3. Test periods 1 through 12. Only period 8 produces a readable receipt with one expected token. Repeating all 12 bytes loses alignment after the header. No hash cracking is needed.

## Reproduce and verify

Run `python Solver-Scripts/hvm_hash_mismatch.py hash-mismatch.zip` with Python 3. The solver prints 8 and the team flag. The 213-byte receipt explicitly labels the flag after the manifest note. Re-encryption matches every byte. XOR round trips work with any key, so the coherent text beyond the known header and unique flag provide the useful checks. Platform acceptance is unknown.

For other files adjust the prefix, offset and token pattern. A short repeated fragment can occur by chance. Obtain more known plaintext if the key exceeds the prefix length.
