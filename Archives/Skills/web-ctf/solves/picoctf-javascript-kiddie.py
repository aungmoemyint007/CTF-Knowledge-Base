#!/usr/bin/env python3
"""
picoCTF 2019 Java Script Kiddie: client-side PNG byte-column shuffling.
The page fetches /bytes and uses a 16-digit key to rotate each byte column before
rendering a PNG. The key is derived from PNG header bytes, ambiguous candidates
are pruned with full PNG chunk CRC validation, then the QR code is decoded.
"""
from itertools import product
from pathlib import Path
import re
import struct
import sys
import time
import zlib

import cv2
import requests


BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://fickle-tempest.picoctf.net:62123"
OUT = Path(__file__).with_name("picoctf-javascript-kiddie.png")
PNG_HEADER = [137, 80, 78, 71, 13, 10, 26, 10, 0, 0, 0, 13, 73, 72, 68, 82]
FLAG_RE = re.compile(r"picoCTF\{[^}]+\}")


def assemble(bytes_: list[int], key: str) -> bytes:
    result = [0] * len(bytes_)
    for i, ch in enumerate(key):
        shifter = ord(ch) - 48
        for j in range(len(bytes_) // 16):
            result[(j * 16) + i] = bytes_[(((j + shifter) * 16) % len(bytes_)) + i]
    while result and result[-1] == 0:
        result.pop()
    return bytes(result)


def valid_png(data: bytes) -> bool:
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return False
    pos = 8
    while pos + 12 <= len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        chunk_type = data[pos + 4:pos + 8]
        start = pos + 8
        end = start + length
        if end + 4 > len(data):
            return False
        expected_crc = struct.unpack(">I", data[end:end + 4])[0]
        actual_crc = zlib.crc32(chunk_type + data[start:end]) & 0xFFFFFFFF
        if expected_crc != actual_crc:
            return False
        pos = end + 4
        if chunk_type == b"IEND":
            return True
    return False


def derive_key(bytes_: list[int]) -> str:
    rows = len(bytes_) // 16
    choices = []
    for col, expected in enumerate(PNG_HEADER):
        matches = [shift for shift in range(min(10, rows)) if bytes_[(shift * 16) + col] == expected]
        if not matches:
            raise RuntimeError(f"no key digit for PNG header column {col}")
        choices.append(matches)

    for combo in product(*choices):
        key = "".join(map(str, combo))
        if valid_png(assemble(bytes_, key)):
            return key
    raise RuntimeError("no valid PNG key candidate found")


def decode_qr(path: Path) -> str:
    image = cv2.imread(str(path))
    if image is None:
        raise RuntimeError(f"failed to load reconstructed PNG: {path}")
    decoded, _, _ = cv2.QRCodeDetector().detectAndDecode(image)
    if not decoded:
        raise RuntimeError("QR decode failed")
    return decoded


def main() -> None:
    started = time.monotonic()
    response = requests.get(BASE + "/bytes", timeout=15)
    response.raise_for_status()
    bytes_ = [int(x) for x in response.text.split()]

    key = derive_key(bytes_)
    OUT.write_bytes(assemble(bytes_, key))
    decoded = decode_qr(OUT)
    match = FLAG_RE.search(decoded)
    if not match:
        raise SystemExit(f"decoded QR did not contain a flag: {decoded!r}")

    print(f"key: {key}")
    print(match.group(0))
    print(f"runtime: {time.monotonic() - started:.1f}s")


if __name__ == "__main__":
    main()
