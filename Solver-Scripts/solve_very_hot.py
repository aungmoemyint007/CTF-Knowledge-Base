#!/usr/bin/env python3
"""Recover RSA plaintext for primes spaced by six; authorized CTF only."""
import argparse
from pathlib import Path
from sympy import integer_nthroot, isprime


def solve(n, e, ct):
    root, _ = integer_nthroot(n, 3)
    q = int(root) + 1
    p, r = q - 6, q + 6
    if p * q * r != n or not all(isprime(x) for x in (p, q, r)):
        raise ValueError('Modulus does not match the expected prime pattern')
    if not 0 <= ct < n:
        raise ValueError('Ciphertext out of range')
    phi = (p - 1) * (q - 1) * (r - 1)
    d = pow(e, -1, phi)
    m = pow(ct, d, n)
    if pow(m, e, n) != ct:
        raise ValueError('Re-encryption verification failed')
    return m.to_bytes((m.bit_length() + 7) // 8, 'big')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    values = {k.strip(): int(v.strip()) for k, v in
              (line.split(':', 1) for line in args.output.read_text().splitlines() if line.strip())}
    print(solve(values['n'], values['e'], values['ct']).decode())
