import sys
import re
from PIL import Image

with Image.open(sys.argv[1]) as image:
    blue = image.getchannel("B")
    bits = ''.join(str(blue.getpixel((x,y)) & 1)
                   for y in range(8,56,2) for x in range(8,56,2))
n = int(bits[:16], 2)
if not 0 < n <= len(bits)-16 or n % 8:
    raise ValueError("Invalid bit length")
payload = int(bits[16:16+n], 2).to_bytes(n//8, "big")
print(n, payload)
if not re.fullmatch(rb'HVM\{[0-9a-f]{24}\}', payload):
    raise ValueError("Unexpected flag")
packet = n.to_bytes(2,"big") + payload
if ''.join(f'{v:08b}' for v in packet) != bits[:16+n]:
    raise ValueError("Packet mismatch")
