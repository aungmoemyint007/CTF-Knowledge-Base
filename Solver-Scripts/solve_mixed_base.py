import base64
import sys
from pathlib import Path

original = Path(sys.argv[1]).read_bytes().strip()
data = base64.b32decode(original)
print('Base32:', len(data))
for i in range(3):
    data = base64.b64decode(data, validate=True)
    print('Base64', i+1, len(data))
print(data.decode())
encoded = data
for _ in range(3):
    encoded = base64.b64encode(encoded)
if base64.b32encode(encoded) != original:
    raise SystemExit('Round-trip verification failed')
print('Round-trip verified')
