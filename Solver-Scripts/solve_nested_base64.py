#!/usr/bin/env python3
"""Decode nested Base64 CTF payloads with a strict bounded loop and round-trip check."""
import argparse
import base64
import binascii
import hashlib
import re
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("--max-layers", type=int, default=128)
    p.add_argument("--prefix", default="ucsyctf")
    args = p.parse_args()
    original = args.input.read_bytes().strip()
    current = original
    count = 0
    for i in range(args.max_layers):
        try:
            decoded = base64.b64decode(current, validate=True)
        except (binascii.Error, ValueError):
            break
        if decoded == current:
            raise SystemExit("Decoder made no progress")
        current = decoded
        count = i + 1
        print(f"Layer {count:3d}: {len(current)} bytes")
    else:
        raise SystemExit("Maximum layer count reached; inspect input")
    print("Input SHA-256:", hashlib.sha256(original).hexdigest())
    print("Decoded layers:", count)
    print("Final payload:", repr(current))
    pattern = rb"^" + re.escape(args.prefix.encode()) + rb"\{[^\r\n]*\}$"
    print("Expected flag format:", bool(re.fullmatch(pattern, current)))
    encoded = current
    for _ in range(count):
        encoded = base64.b64encode(encoded)
    print("Round-trip exact match:", encoded == original)
    if encoded != original:
        raise SystemExit("Round-trip verification failed")


if __name__ == "__main__":
    main()
