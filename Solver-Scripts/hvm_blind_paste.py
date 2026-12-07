import base64 as b, zipfile, sys
with zipfile.ZipFile(sys.argv[1]) as z:
    token = z.read('token.txt').strip()
flag = bytes.fromhex(b.b32decode(b.b64decode(token, validate=True)).decode())
if b.b64encode(b.b32encode(flag.hex().encode())) != token:
    raise ValueError('Round trip failed')
print(flag.decode())
