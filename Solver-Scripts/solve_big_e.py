#!/usr/bin/env python3
"""RSA common-modulus recovery for authorized CTF exercises (Python 3.8+)."""
import argparse
from pathlib import Path
from math import gcd


def solve(n, e_1, e_2, ct_1, ct_2):
    if n <= 1 or min(e_1, e_2) <= 0 or gcd(e_1, e_2) != 1:
        raise ValueError('Expected positive coprime exponents and a valid modulus')
    if not all(0 <= c < n and gcd(c, n) == 1 for c in (ct_1, ct_2)):
        raise ValueError('Ciphertexts must be invertible modulo n')
    a = pow(e_1, -1, e_2) if e_2 > 1 else 0
    b = (1 - a * e_1) // e_2
    m = pow(ct_1, a, n) * pow(ct_2, b, n) % n
    if pow(m, e_1, n) != ct_1 or pow(m, e_2, n) != ct_2:
        raise ValueError('Re-encryption verification failed')
    return m.to_bytes((m.bit_length() + 7) // 8, 'big'), a, b


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    values = dict((k.strip(), int(v)) for k, v in (line.split('=', 1) for line in args.output.read_text().splitlines() if line.strip()))
    flag, a, b = solve(**values)
    print(f'Bezout coefficients: {a}, {b}')
    print('Plaintext:', flag.decode())
    print('Both re-encryption checks passed.')
