import re
import sys
import zipfile

def xor(data, key):
    return bytes(v ^ key[i % len(key)] for i, v in enumerate(data))

with zipfile.ZipFile(sys.argv[1]) as z:
    data = z.read("receipt.enc")
header = b"# RECEIPT --"
stream = xor(data[:len(header)], header)
hits = []
for size in range(1, len(stream) + 1):
    key = stream[:size]
    plain = xor(data, key)
    if not plain.startswith(header) or not plain.isascii():
        continue
    flags = re.findall(rb"HVM\{[0-9a-f]{24}\}", plain)
    if len(flags) == 1 and xor(plain, key) == data:
        hits.append((size, flags[0].decode()))
if len(hits) != 1:
    sys.exit("Expected one matching period and flag")
print(*hits[0])
