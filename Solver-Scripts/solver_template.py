#!/usr/bin/env python3
"""Local CTF artifact inspection starter."""
import argparse
import hashlib
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('artifact', type=Path)
    args = parser.parse_args()
    digest = hashlib.sha256()
    size = 0
    with args.artifact.open('rb') as stream:
        header = stream.read(32)
        digest.update(header)
        size += len(header)
        while chunk := stream.read(1024 * 1024):
            digest.update(chunk)
            size += len(chunk)
    print('Size:', size)
    print('SHA256:', digest.hexdigest())
    print('Header:', header.hex())
    # Add challenge-specific analysis and verification here.


if __name__ == '__main__':
    main()
