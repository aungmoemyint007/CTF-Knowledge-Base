"""Replay the recovered period-three substitutions and check every byte."""
import sys
from pathlib import Path

KEYS = ["phaetqukgrobfidnvwsmyzjcxl","cvjtxmobpaufhkgdiyzlswrqen","nuqxaposfwyclrivkgetzjdbmh"]
ABC = 'abcdefghijklmnopqrstuvwxyz'


def transform(text, reverse=False):
    result = []
    i = 0
    for ch in text:
        if ch in ABC:
            key = KEYS[i % 3]
            src, dst = (key, ABC) if reverse else (ABC, key)
            ch = dst[src.index(ch)]
            i += 1
        result.append(ch)
    return ''.join(result)


if __name__ == '__main__':
    raw = Path(sys.argv[1]).read_bytes()
    plain = transform(raw.decode())
    if transform(plain, True).encode() != raw:
        raise ValueError('Round trip failed')
    print(plain[plain.rindex('lactf{'):])
