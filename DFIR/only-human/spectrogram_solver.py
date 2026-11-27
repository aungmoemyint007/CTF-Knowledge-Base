"""Recover the spectrogram from the challenge-specific malformed PCM WAV."""
import argparse
import struct
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("wav", type=Path)
    parser.add_argument("--output", default="flag.png")
    args = parser.parse_args()
    with args.wav.open("rb") as f:
        raw = f.read(32 * 1024 * 1024 + 1)
    if len(raw) > 32 * 1024 * 1024:
        raise ValueError("Input exceeds 32 MiB")
    if raw[:4] != b"RIFF" or raw[8:12] != b"WAVE":
        raise ValueError("Not a RIFF WAV")
    if raw[12:16] != b"fmt " or len(raw) < 36:
        raise ValueError("Unexpected format chunk")
    fmt, channels, rate, _, align, bits = struct.unpack_from("<HHIIHH", raw, 20)
    if (fmt, channels, rate, align, bits) != (1, 1, 44100, 2, 16):
        raise ValueError("Expected challenge PCM format")
    # Known malformed challenge layout; not a generic WAV parser.
    marker = 117
    if raw[marker:marker+4] != b"data" or len(raw) < marker+8:
        raise ValueError("Unexpected data offset")
    size = struct.unpack_from("<I", raw, marker+4)[0]
    start = marker+8
    if size % 2 or size < 2048 or start+size > len(raw):
        raise ValueError("Invalid PCM size")
    audio = np.frombuffer(raw[start:start+size], dtype="<i2")
    plt.figure(figsize=(18, 4))
    plt.specgram(audio.astype(float), NFFT=1024, Fs=rate,
                 noverlap=950, vmin=5, vmax=48)
    plt.ylim(2700, 5300)
    plt.xlim(1, 5.95)
    plt.savefig(args.output, dpi=150)
    plt.close()

if __name__ == "__main__":
    main()
