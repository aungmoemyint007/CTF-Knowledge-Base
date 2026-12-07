# Spreading secrets

LA CTF 2026, AVDestroyer, ACM at UCLA (MIT per prompt). Cryptography, 100 points.

Input SHA-256 `74e422245846d4a11d2fe03aaa3ef08e9797f837b89e809184b380692fb6dfb8`

## Recover

Install python-flint with pip. Run `python Solver-Scripts/la_spreading.py chall.py`. The script reads constants without executing the challenge. Root finding can take several minutes. Append a quoted candidate as a second argument for fast verification.

Ordinary interpolation needs more shares. Here the public cubic generator g starts at the secret S. At x=1 every coefficient contributes equally. Starting with T=X, accumulate T and replace it by g(T) ten times over GF(p). Subtract the observed share. The resulting polynomial has degree 3^9 = 19683. Find field roots, decode minimal big-endian bytes and check flag syntax. This assumes the secret fits below p. Multiple roots can match one share.

## Evidence and lesson

A candidate from [Merzoug Rayane's write-up](https://merzoug-rayane.com/cyber/writeups/LACTF/spreading-secrets) reproduced the supplied share exactly by direct integer recurrence. Adding a newline failed. Platform acceptance unknown. Look for deterministic relationships between coefficients before applying threshold assumptions. Standard Shamir sharing samples independent uniform nonconstant coefficients.
