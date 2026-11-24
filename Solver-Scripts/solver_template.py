#!/usr/bin/env python3
"""Local CTF artifact inspection starter."""
import argparse
import hashlib
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('artifact', type=Path)
    args = parser.parse_args()
    data = args.artifact.read_bytes()
    print('Size:', len(data))
    print('SHA256:', hashlib.sha256(data).hexdigest())
    print('Header:', data[:32].hex())
    # Add challenge-specific analysis and verification here.


if __name__ == '__main__':
    main()
