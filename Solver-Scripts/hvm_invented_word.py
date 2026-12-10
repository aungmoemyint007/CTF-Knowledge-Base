import io
import re
import sys
import wave
import zipfile

with zipfile.ZipFile(sys.argv[1]) as archive:
    with archive.open("clip_032.wav") as src:
        raw = src.read(8_388_609)
if len(raw) > 8_388_608:
    raise ValueError("WAV exceeds 8 MiB")
with wave.open(io.BytesIO(raw)) as wav:
    if wav.getnchannels() != 1 or wav.getsampwidth() != 2:
        raise ValueError("Expected mono 16-bit PCM")
    samples = wav.readframes(wav.getnframes())[::2]
bits = ''.join(str(v & 1) for v in samples)
if len(bits) < 16:
    raise ValueError("Missing length")
size = int(bits[:16], 2)
end = 16 + size * 8
if not size or end > len(bits):
    raise ValueError("Invalid length")
payload = int(bits[16:end], 2).to_bytes(size, 'big')
if not re.fullmatch(rb'HVM\{[0-9a-f]{24}\}', payload):
    raise ValueError("Unexpected token format")
packet = len(payload).to_bytes(2, 'big') + payload
expected = [(byte >> shift) & 1 for byte in packet for shift in reversed(range(8))]
if expected != [v % 2 for v in samples[:end]]:
    raise ValueError("Packet mismatch")
print(payload.decode())
