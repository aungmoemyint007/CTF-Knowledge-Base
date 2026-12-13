# RSA Attacks

## Damaged PEM With Partial Prime MSBs

When a PEM private key is masked or visually corrupted, do not treat the base64 as an all-or-nothing parse. Decode every fully known base64 quad and map the resulting byte ranges onto PKCS#1 DER fields.

Useful checks:

1. PKCS#1 RSA private keys are a DER sequence of INTEGERs: version, `n`, `e`, `d`, `p`, `q`, `dP`, `dQ`, `qInv`.
2. A 1024-bit prime often appears as `02 81 81 00 || prime_bytes` because DER adds a leading zero when the high bit is set.
3. If intact base64 reveals high bytes of `p` or `q`, write the factor as `known_high * 2^k + x` and use univariate Coppersmith when `x` is below the small-root bound.
4. Known base64 characters adjacent to unknown groups can still constrain missing bytes; one base64 character can cut a byte brute force from 256 to 4 candidates.

Example: `crypto_fractured_seal` leaked all but the final byte of `n` and 72 high bytes of `q`; Coppersmith recovered the remaining 448 low bits of `q`.
