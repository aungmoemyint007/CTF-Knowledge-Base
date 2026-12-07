#!/usr/bin/env python3
"""Recover and verify a Vigenere flag using known plaintext and key period."""
import argparse
import re
import string
from pathlib import Path

def letters(text):
    return [ord(c.lower()) - 97 for c in text if c in string.ascii_letters]

def transform(text, key, offset=0, encrypt=False):
    out = []
    for ch in text:
        if ch not in string.ascii_letters:
            out.append(ch)
            continue
        shift = key[offset % len(key)]
        offset += 1
        base = 65 if ch.isupper() else 97
        out.append("?" if shift is None else chr(
            (ord(ch) - base + (shift if encrypt else -shift)) % 26 + base))
    return "".join(out)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ciphertext", type=Path)
    parser.add_argument("intro", type=Path)
    parser.add_argument("--period", type=int, default=161)
    args = parser.parse_args()
    ct = args.ciphertext.read_text()
    pt = letters(args.intro.read_text())
    cipher = letters(ct)
    if args.period <= 0 or not pt or len(pt) > len(cipher):
        parser.error("Invalid period or known plaintext length")
    key = [None] * args.period
    for i, (p, c) in enumerate(zip(pt, cipher)):
        shift = (c - p) % 26
        j = i % args.period
        if key[j] is not None and key[j] != shift:
            parser.error("Inconsistent key period or plaintext alignment")
        key[j] = shift
    decoded = transform(ct, key)
    flags = list(re.finditer(r"HVM\{[A-Za-z0-9_]+\}", decoded))
    if not flags:
        parser.error("No fully recovered HVM flag")
    for m in flags:
        offset = len(letters(ct[:m.start()]))
        if transform(m.group(), key, offset, True) != ct[m.start():m.end()]:
            raise ValueError("Flag round-trip mismatch")
        print(f"Verified flag: {m.group()}")
        print(f"Key phase: {offset % args.period}")
    print(f"Recovered {sum(k is not None for k in key)}/{args.period} key positions")

if __name__ == "__main__":
    main()
