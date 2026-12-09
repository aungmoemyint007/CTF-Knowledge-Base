# owl-in-the-room-tone

OpenPandora HVM · Forensics · 100 points. Private notes for the supplied challenge. Team token and recording omitted.

SHA-256 `c1f5a1287784d5a2f610478a867dc22e7c0bc86b1bbe460dd68de4e69b0bfde4`

## Reproduce

```sh
python -m pip install numpy
python Solver-Scripts/hvm_owl.py c01_roomtone_event_open_01.wav
```

## Evidence

At 8 kHz skip 800 samples and split into 160-sample symbols. Compare squared complex correlations at the exact frequencies. The stronger tone gives zero at 780 Hz or one at 1170 Hz. Pack most significant bit first. The first byte starts immediately. Other bit offsets and inverted polarity yielded no matching token.

The 29-byte token spans 0.10 to 4.74 seconds. Mapping its 232 bits back to tones gives a minimum expected-to-alternative power ratio above 1599. Platform acceptance is unknown.

## Reuse

When tones fall between FFT bins, evaluate the supplied frequencies directly. Quiet tails can produce arbitrary bits, so check framing and signal strength. For other recordings adjust sample timing and flag syntax.
