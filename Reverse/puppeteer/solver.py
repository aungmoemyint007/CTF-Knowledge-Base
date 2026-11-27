import argparse
from pathlib import Path

def solve(path):
    with Path(path).open("rb") as f:
        f.seek(0x9020)
        d = f.read(17 + 255)
    if len(d) < 17 or not 1 <= d[16] <= len(d)-17:
        raise ValueError("Unexpected challenge layout")
    key = (0x210002366a63c01c).to_bytes(8, "little")
    flag = bytes(((d[17+i]-97*i)&255)^d[8+i%8]^key[i%8]
                 for i in range(d[16]))
    if not flag.startswith(b"RxR{") or not flag.endswith(b"}"):
        raise ValueError("Unexpected flag format")
    return flag.decode("ascii")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("binary")
    print(solve(parser.parse_args().binary))
