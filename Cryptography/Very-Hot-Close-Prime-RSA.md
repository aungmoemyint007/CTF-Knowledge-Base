# very-hot — closely spaced three-prime RSA

- Event: HVM, 150 points; originally LA CTF 2024 by Red Guy (MIT, ACM at UCLA).
- Category: Cryptography / RSA factorization. Local authorized CTF artifacts only.
- SHA-256 src.py: 9369ecdc0dad7c4acbab0f5cce885903015226dd7f883ce48552cc72520aaf51
- SHA-256 out.txt: 0b99d5b7d5be2706e65e2720eec9bf628c73d5d58b959f15b16349a062beaa40

## Observations and hypothesis
For p=q-6 and r=q+6, n=q^3-36q. For q>=13, (q-1)^3<n<q^3, so q=floor(cuberoot(n))+1. Use exact integer arithmetic. Verify p*q*r=n and primality; compute phi=(p-1)(q-1)(r-1), invert e, decrypt, and re-encrypt.

## Commands and verification
Run `python -m pip install sympy` then `python Solver-Scripts/solve_very_hot.py out.txt`. Tested locally with SymPy 1.14.0 on the supplied artifacts: all three prime checks passed, product matched n, re-encryption matched ct, and HVM-format plaintext was recovered. Scoreboard acceptance unknown. Flag and original artifacts omitted from repository.

## Failed attempts and detection
No failed tests in the successful local run. Generic factoring and floating-point roots were unnecessary. Detect fixed additive prime offsets, equal spacing, or a shared prime seed. Multi-prime RSA alone is not a vulnerability. Reject moduli that do not fit the pattern; use independent primes and standard libraries/padding in production.

## Solver
[solve_very_hot.py](../Solver-Scripts/solve_very_hot.py), Python 3.8+ and SymPy.
