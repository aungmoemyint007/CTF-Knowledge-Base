#!/usr/bin/env python3
"""Verify a previously recovered CAN/UDS firmware image; no CAN reassembly."""
import argparse
import binascii
import hashlib
import io
import zipfile
from pathlib import Path

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("firmware", type=Path)
    p.add_argument("--expected-crc32", default="170FB8E9")
    p.add_argument("--member", default="immo_key.bin")
    args = p.parse_args()
    data = args.firmware.read_bytes()
    crc = f"{binascii.crc32(data) & 0xffffffff:08X}"
    print(f"size={len(data)} sha256={hashlib.sha256(data).hexdigest()} crc32={crc}")
    if crc != args.expected_crc32.upper().removeprefix("0X"):
        raise SystemExit("CRC32 mismatch")
    pos = data.find(b"PK\x03\x04")
    if pos < 0:
        raise SystemExit("No ZIP local header found")
    print(f"zip_header_offset={pos}")
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        bad = archive.testzip()
        if bad:
            raise SystemExit(f"ZIP integrity failure: {bad}")
        print(f"members={archive.namelist()}")
        if args.member not in archive.namelist():
            raise SystemExit(f"Missing member: {args.member}")
        payload = archive.read(args.member)
        print(f"member={args.member} bytes={len(payload)}")
        print(payload.decode("utf-8", errors="replace"))
if __name__ == "__main__":
    main()
