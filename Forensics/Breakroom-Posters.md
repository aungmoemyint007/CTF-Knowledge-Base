# breakroom-posters

OpenPandora HVM · Forensics · 200 points. Private notes omit the team image and flag.

PNG SHA-256 `cb56e5370992cd331b0a80e2e9da1aa55e710021be1545fcc17dd0fc795ddf94`

## Reproduce

```sh
python -m pip install Pillow
python Solver-Scripts/hvm_breakroom_posters.py c06_breakroom_posters_event_open_01.png
```

## Find the grid

Reading every blue LSB from the top left gave a zero length. Inspect the coordinates where blue is odd. All 109 set bits occur on even rows and columns. Their horizontal span is 10 through 54. Allow for zero bits at the margins. Testing an eight-pixel inset on the 64×64 image gives 24 samples per row. Start at zero-based (8,8), advance two pixels horizontally through x=54, then advance two rows. Only the first 248 sampled pixels matter.

## Verify

Pack most significant bit first. Header 0x00e8 counts 232 bits, giving 29 bytes. The payload matches the HVM token format and the rebuilt packet matches all 248 sampled bits. Platform acceptance is unknown.

For other images inspect coordinate spacing, test offsets and row widths, and distinguish bit counts from byte counts. Preserve the original pixels. Deblurring can destroy parity.
