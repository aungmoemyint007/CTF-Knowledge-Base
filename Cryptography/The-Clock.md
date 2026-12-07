# The clock

LA CTF 2026 by freed, ACM at UCLA, MIT per prompt. Cryptography, 100 points.

## Reproduce

Install dependencies with `python -m pip install sympy cryptography`. Run `python Solver-Scripts/la_clock.py chall.py output.txt` using the supplied paths. The solver parses the incomplete source as text.

## Recover the field and shared point

The modulus assignment is blank. Clock addition multiplies y + ix with i squared equal to minus one. Unit norm gives x² + y² = 1 modulo p. Take the integer gcd of x² + y² − 1 across the base and both public points. Here the gcd is prime. In other cases check for extra shared factors.

Since p is 3 modulo 4, the norm-one group has order p+1. Its factors are small. Using p−1 would target the wrong group. Bounded factorization worked quickly here. Check for unresolved composite factors before reusing this method.

Strip factors while the reduced exponent still maps the base to identity (0,1). For each prime power m dividing the resulting order N exactly, raise both base and target to N/m. Enumerate this small subgroup and combine exponent residues by CRT. These equivalent scalars suffice for key agreement.

Both reconstructed public keys matched and both shared points agreed. Hash decimal x,y with a single comma and no spaces using MD5. Use the raw digest for AES-ECB and remove PKCS7 padding. Re-encryption reproduced all 32 bytes. Platform acceptance unknown.

## SHA-256

```
01163234066ec5d39e961fd584bc54c09041d3827b328df31700455a1759efc8  upload/chall (7).py
4e3f3c7a3a22a8e5075465423dc5df22be6efb6e1dc4d49683d8e1c3d714d6a8  upload/output (1)(2).txt
```
