import re
import sys
from pathlib import Path

def transform(text, decrypt):
    stream = [ord(c)-97 for c in 'lactf']
    out = []
    i = 0
    for c in text:
        if c.isascii() and c.isalpha():
            base = 65 if c.isupper() else 97
            x = ord(c)-base
            y = (x + (-1 if decrypt else 1)*stream[i]) % 26
            stream.append(y if decrypt else x)
            i += 1
            c = chr(base+y)
        out.append(c)
    return ''.join(out)

ct = Path(sys.argv[1]).read_text(encoding='utf8')
pt = transform(ct, True)
if transform(pt, False) != ct:
    raise ValueError('Round trip failed')
if not pt.startswith('AAAAA'):
    raise ValueError('Opening crib mismatch')
flag, = re.findall(r'lactf\{[a-z_]+\}', pt)
print(flag)
