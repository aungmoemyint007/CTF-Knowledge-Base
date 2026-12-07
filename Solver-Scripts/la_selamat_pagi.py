from pathlib import Path
import re
import sys

# Aligned Indonesian cribs and the known competition prefix.
pairs = [('efe','ini'), ('kqkbkx','adalah'), ('czwkf','pesan'),
         ('akfs','yang'), ('wzdcjtfk','sempurna'), ('ieqku','tidak'),
         ('lzfqztk','bendera'), ('bkvim','lactf')]
key = {}
for cipher, plain in pairs:
    if len(cipher) != len(plain):
        raise ValueError('Misaligned crib')
    for c,p in zip(cipher, plain):
        if key.setdefault(c,p) != p or len(set(key.values())) != len(key):
            raise ValueError('Conflicting substitution')
def translate(text, table):
    return ''.join((table[c.lower()].upper() if c.isupper() else table[c])
                   if c.isascii() and c.isalpha() else c for c in text)
source = Path(sys.argv[1]).read_text()
plain = translate(source, key)
if translate(plain, {v:k for k,v in key.items()}) != source:
    raise ValueError('Round trip failed')
flag, = re.findall(r'lactf\{[a-z_]+\}', plain)
print(flag)
