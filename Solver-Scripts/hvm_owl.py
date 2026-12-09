import wave, sys, re
import numpy as np

with wave.open(sys.argv[1], 'rb') as w:
    if (w.getframerate(),w.getnchannels(),w.getsampwidth()) != (8000,1,2):
        raise ValueError('Expected mono 8 kHz 16-bit PCM')
    w.setpos(800)
    x = np.frombuffer(w.readframes(w.getnframes()-800), dtype='<i2')
frames = x[:len(x)//160*160].reshape(-1,160)
tones = np.exp(-2j*np.pi*np.arange(160)[:,None]*np.array([780,1170])/8000)
power = abs(frames @ tones)**2
bits = power.argmax(axis=1)
for flip in (0,1):
    for offset in range(8):
        data = np.packbits(bits[offset:] ^ flip).tobytes()
        for m in re.finditer(rb'HVM\{[ -~]{1,100}?\}',data):
            start = offset + 8*m.start()
            expected = np.unpackbits(np.frombuffer(m[0],dtype='u1')) ^ flip
            p = power[start:start+len(expected)]
            ratio = p[np.arange(len(p)),expected]/p[np.arange(len(p)),1-expected]
            print(m[0].decode(), 'start bit',start,'flip',flip,'minimum power ratio',ratio.min())
