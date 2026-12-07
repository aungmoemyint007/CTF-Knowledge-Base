#!/usr/bin/env python3
"""Recover textbook RSA plaintext from a shared-prime CTF handout."""
import argparse
import itertools
import math
import re
from pathlib import Path
from zipfile import ZipFile

def solve(text):
    moduli = {int(i): int(n) for i, n in re.findall(r'brother_(\d+): n = (\d+)', text)}
    e = int(re.search(r'^e = (\d+)', text, re.M)[1])
    target, ciphertext = map(int, re.search(r'message to brother_(\d+): c = (\d+)', text).groups())
    n = moduli[target]
    for (i, ni), (j, nj) in itertools.combinations(moduli.items(), 2):
        p = math.gcd(ni, nj)
        if target not in (i, j) or not 1 < p < min(ni, nj):
            continue
        q = n // p
        if p == q:
            continue
        d = pow(e, -1, (p - 1) * (q - 1))
        m = pow(ciphertext, d, n)
        if pow(m, e, n) != ciphertext:
            raise ValueError('Re-encryption verification failed')
        return (i, j), p, m.to_bytes((m.bit_length()+7)//8, 'big')
    raise ValueError('No nontrivial shared factor for the target modulus')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('handout', type=Path)
    args = parser.parse_args()
    if args.handout.suffix.lower() == '.zip':
        with ZipFile(args.handout) as archive:
            if archive.getinfo('keys.txt').file_size > 1_000_000:
                parser.error('keys.txt is unexpectedly large')
            text = archive.read('keys.txt').decode('ascii')
    else:
        text = args.handout.read_text(encoding='ascii')
    pair, p, message = solve(text)
    print(f'Shared prime: brothers {pair}, {p.bit_length()} bits')
    print(f'Verified plaintext: {message.decode("ascii")}')

if __name__ == '__main__':
    main()
