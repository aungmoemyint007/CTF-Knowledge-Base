from pathlib import Path
import sys

def solve(path):
    with Path(path).open("rb") as f:
        f.seek(0xa020)
        d = f.read(17 + 255)
    if len(d) < 17 or not 1 <= d[16] <= len(d)-17:
        raise ValueError("Unexpected challenge data layout")
    key = (0x4d5d6cb302b56f62).to_bytes(8, "little")
    flag = bytes(((d[17+i]-31*i)&255)^d[8+i%8]^key[i%8]
                 for i in range(d[16]))
    if not flag.startswith(b"RxR{") or not flag.endswith(b"}"):
        raise ValueError("Unexpected flag format")
    return flag.decode("ascii")

if __name__ == "__main__":
    print(solve(sys.argv[1]))
