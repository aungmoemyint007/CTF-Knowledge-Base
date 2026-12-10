import ast
import re
import sys
from pathlib import Path

source = Path(sys.argv[1]).read_text()
pt = ast.literal_eval(re.search(r'^pt\s*=\s*(.+)$', source, re.M)[1])
ct = bytes.fromhex(re.search(r'^#\s*ct\s*=\s*([0-9a-fA-F]+)\s*$', source, re.M)[1])
if not pt or len(pt) != len(ct):
    raise ValueError("Need aligned plaintext and ciphertext")
stream = bytes(a ^ b for a,b in zip(pt,ct))
for n in range(1, len(stream)):
    key = stream[:n]
    if bytes(v ^ key[i%n] for i,v in enumerate(pt)) == ct:
        if re.fullmatch(rb'lactf\{[ -~]+\}', key):
            print(len(pt), n, key.decode())
            break
else:
    raise ValueError("No matching repeated key")
