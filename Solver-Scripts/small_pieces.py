import re, base64, sys
with open(sys.argv[1]) as f:
    parts = sorted((int(i), d) for i,d in re.findall(r'/api/export\?part=(\d+)&d=(\S+)', f.read()))
if [i for i,d in parts] != list(range(6)):
    raise ValueError("Missing or duplicate part")
s = ''.join(d for i,d in parts)
raw = base64.b64decode(s + '='*(-len(s)%4), validate=True)
if base64.b64encode(raw).decode().rstrip('=') != s or not re.fullmatch(rb'HVM\{[^{}]+\}',raw):
    raise ValueError("Verification failed")
print(raw.decode())
