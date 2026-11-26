# PNG chunk integrity — synthetic lab

- Event: self-generated authorized offline fixture; no third-party target.
- Category: Forensics / easy-medium.
- References: [PNG specification, chunk layout and CRC](https://www.w3.org/TR/png-3/); [Python zlib.crc32](https://docs.python.org/3/library/zlib.html#zlib.crc32). Reference links are provided for follow-up; not fetched during this run.
- Artifact SHA256: 3a2c0732b95656e881e279597699d483cdd04c88526ac6930ff3380d9b796697 (local fixture, compression output may vary by zlib version).
- Detection: PNG signature, then big-endian length, four-byte type, data, CRC. CRC covers type and data, not length. Inspect tEXt keyword/value separated by NUL and bytes following IEND. Trailing bytes are suspicious, not proof of a flag.
- Verification: local Python execution recovered CTF{png_chunk_crc_verified} from a generated tEXt chunk and compared it to the known fixture value. No competition platform submission.
- Negative tests: altered text with unchanged CRC, oversized length, truncated CRC, missing IEND and bad signature were all rejected; appended EXTRA was detected separately.
- Missed clues / failed approaches: no exploratory failures recorded. Negative tests demonstrate why blindly searching printable strings or trusting lengths is insufficient.
- Limitations: CRC is not cryptographic authentication; this parser is not a complete PNG validator, does not validate chunk ordering, decode pixels, or decompress zTXt/iTXt. Use bounded input sizes for untrusted files. Preserve original bytes and hashes before any repair.

## Reproduce

Save the following as png_lab.py and run `python3 png_lab.py`. Standard library only. This is the locally executed synthetic test script.

```python
import struct,zlib,hashlib
SIG=b'\x89PNG\r\n\x1a\n'
def chunk(t,d):
 return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
def inspect(b):
 if not b.startswith(SIG): raise ValueError('signature')
 p=8; out=[]
 while p<len(b):
  if len(b)-p<12: raise ValueError('truncated chunk')
  n=struct.unpack_from('>I',b,p)[0]
  if n>0x7fffffff or n>len(b)-p-12: raise ValueError('invalid length')
  t=b[p+4:p+8]; d=b[p+8:p+8+n]; c=struct.unpack_from('>I',b,p+8+n)[0]
  if zlib.crc32(t+d)&0xffffffff != c: raise ValueError('CRC mismatch')
  out.append((t,d)); p+=12+n
  if t==b'IEND':
   if n: raise ValueError('invalid IEND')
   return out,b[p:]
 raise ValueError('missing IEND')
flag=b'CTF{png_chunk_crc_verified}'
b=SIG+chunk(b'IHDR',struct.pack('>IIBBBBB',1,1,8,0,0,0,0))+chunk(b'tEXt',b'Comment\0'+flag)+chunk(b'IDAT',zlib.compress(b'\0\x80'))+chunk(b'IEND',b'')
rows,tail=inspect(b)
assert [d.split(b'\0',1)[1] for t,d in rows if t==b'tEXt']==[flag] and not tail
print('valid flag:',flag.decode(),'sha256:',hashlib.sha256(b).hexdigest())
assert inspect(b+b'EXTRA')[1]==b'EXTRA';print('trailer detected')
for name,x in [('CRC',b.replace(flag,flag.replace(b'png',b'jpg'))),('length',b[:8]+b'\xff'*4+b[12:]),('truncation',b[:-1]),('missing IEND',b[:-12]),('signature',b[1:])]:
 try: inspect(x)
 except ValueError as e: print(name,'rejected:',e)
 else: raise RuntimeError(name)
```

Run without Python -O so the test assertions remain enabled. For real challenge inputs, apply inspect to bounded file bytes and inspect returned chunk types/data; do not treat CRC success alone as flag verification.
