#!/usr/bin/env python3
"""Decode decimal-precision steganography in the Audited Blend handout."""
import argparse
import csv
import io
import re
from zipfile import ZipFile

def solve(path):
    with ZipFile(path) as archive:
        info = archive.getinfo("submission.csv")
        if info.file_size > 10_000_000:
            raise ValueError("CSV exceeds size limit")
        with archive.open(info) as raw:
            rows = list(csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8-sig", newline="")))
    ids = [int(row["id"]) for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate IDs")
    anomalies = []
    for row in rows:
        value = row["prediction"]
        if re.fullmatch(r"[01]\.\d{7}", value):
            anomalies.append((int(row["id"]), value))
        elif not re.fullmatch(r"[01]\.\d{6}", value):
            raise ValueError(f"Unexpected prediction format: {value!r}")
    flag = "".join(chr(int(value[-3:])) for _, value in sorted(anomalies))
    if not re.fullmatch(r"HVM\{[0-9a-f]+\}", flag):
        raise ValueError(f"Unexpected decoded text: {flag!r}")
    return flag

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip_file")
    print(solve(parser.parse_args().zip_file))
