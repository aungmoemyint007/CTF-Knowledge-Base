# LCG — predictable PRNG and multi-prime RSA

Category: Cryptography. Locally verified; scoreboard acceptance unknown.

## Evidence
The challenge generator specifies a known seed, eight 512-bit primes, six full-state leaks and little-endian ciphertext. Public modulus: 4090 bits; exponent: 65537. The first accepted prime batch matched N at generator indices 368, 1165, 1439, 6875, 9955, 11587, 12208, 13047.

## Method
For consecutive states x, let t[i] = x[i+1]-x[i]. Since t[i+1] = a*t[i] mod m, gcd of |t[i+2]*t[i]-t[i+1]^2| gives a multiple of m. Here the gcd itself works. Recover a = t[1]*inverse(t[0],m) mod m, c = x[1]-a*x[0] mod m. Replay every leak. Generate candidate primes, preserving the original bit-length and batch rules. Verify eight distinct primes multiply to N. Calculate phi = product(p-1), d = inverse(e,phi), decrypt little-endian ciphertext and re-encrypt for equality.

## Reproduction
Install sympy and cryptography; run python Solver-Scripts/lcg_rsa_solver.py lcg_handout.zip.

## Failed attempts and limitations
PyCryptodome was unavailable; switched to cryptography and SymPy. Source asserts CTF framing but actual plaintext uses HVM framing. GCD may give a multiple of the actual modulus and modular inverse may fail on other datasets; reject unsupported cases. Iteration limit 100000. Original handout and team-specific flag omitted. No scoreboard acceptance verified.

## Detection and prevention
Look for full-state leaks and deterministic key generation. Never use LCGs for cryptographic primes; use vetted cryptographic randomness and RSA implementations.
