from pathlib import Path
import sys

def solve(path):
    with Path(path).open("rb") as f:
        f.seek(0x7020)
        d = f.read(272)
    if len(d) < 17 or not 1 <= d[16] <= len(d)-17:
        raise ValueError("Unexpected data layout")
    k = (0xb1b7509a1e72f546).to_bytes(8,"little")
    h = 0x811c9dc5
    for x in d[:16]:
        pre = h ^ x
        h = pre * 0x1000193 & 0xffffffff
    if pre == 0xede6c641:
        raise ValueError("Alternate validation branch")
    flag = bytes(((d[17+i]+5*i)&255)^d[8+i%8]^k[i%8] for i in range(d[16]))
    if any(((c^d[8+i%8]^k[i%8])-d[17+i]-5*i)&255 for i,c in enumerate(flag)):
        raise ValueError("Validation failed")
    return flag.decode("ascii")

if __name__ == "__main__":
    print(solve(sys.argv[1]))
