"""Run python ghostlog.py recording.bin"""
import hashlib, pathlib, re, struct, sys, zlib

data = pathlib.Path(sys.argv[1]).read_bytes()
magic, version, count, seed, reserved = struct.unpack(">8s2sH16s4s", data[:32])
if magic != b"GHOSTLOG" or version != bytes([1, 0]):
    # Version bytes are 01 00 in this export.
    raise ValueError("Unexpected header")
pos = 32
frames = []
for _ in range(count):
    kind, nonce, size = struct.unpack_from(">B8sH", data, pos)
    end = pos + 11 + size
    if zlib.crc32(data[pos:end]) != struct.unpack_from(">I", data, end)[0]:
        raise ValueError(f"CRC mismatch at {pos}")
    frames.append((kind, nonce, data[pos+11:end]))
    pos = end + 4
if pos != len(data) or not any(b"SHA256(seed||nonce||'ghostlog-redact-v1'||be32(block))" in p for t,n,p in frames if t == 2):
    raise ValueError("Unexpected framing or policy")
(nonce, payload), = [(n,p) for t,n,p in frames if t == 222]
prefix = seed + nonce + b"ghostlog-redact-v1"
stream = b"".join(hashlib.sha256(prefix + struct.pack(">I", i)).digest()
                  for i in range((len(payload)+31)//32))
plain = bytes(a ^ b for a,b in zip(payload, stream))
if not re.fullmatch(rb"cockpit-clearance-token: HVM\{[0-9a-f]{24}\}", plain):
    raise ValueError("Unexpected plaintext")
print(plain.decode())
