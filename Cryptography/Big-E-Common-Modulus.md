# big e — RSA common modulus

- Challenge: HVM, 150 points; originally LA CTF 2025 by freed (MIT, ACM at UCLA).
- Scope: authorized CTF, offline supplied parameters. No platform submission.
- SHA-256 of normalized parameter transcription: 4339446de722e6b7983acaf30283255af39515c709d64a51c5a7d64ba33afdfa (not an original file hash).

## Evidence and hypothesis
The generator encrypts the same integer with the same modulus and two public exponents, 51487 and 36683. Their gcd is 1. Extended Euclid yields a=617 and b=-866, satisfying a*e1+b*e2=1. Recover m=(c1^a*c2^b) mod n, using a modular inverse for the negative exponent. Both ciphertexts are invertible modulo n.

## Reproduction and verification
Python 3.8+, standard library only: `python Solver-Scripts/solve_big_e.py big_e_output.txt`. Both re-encryption checks passed on supplied values. HVM-format plaintext recovered; scoreboard acceptance unknown. No failed attempts in this run. Raw parameters and flag omitted from repository notes.

## Transferable technique
Detect identical n with distinct exponents, identical unpadded plaintext and coprime exponents. Check gcd(ciphertext,n) before inversion; a nontrivial gcd may expose a factor instead. If exponent gcd is not 1, the direct method recovers a power of m, not necessarily m. Identical moduli alone do not establish a common plaintext. Avoid floating point, generic factoring, and brute-force private exponents. Independently generate keys and use randomized RSA-OAEP in real applications.

## Solver
[solve_big_e.py](../Solver-Scripts/solve_big_e.py).
