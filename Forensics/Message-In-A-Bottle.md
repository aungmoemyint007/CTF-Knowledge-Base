# Message In A Bottle — Outback Overflow 2026

- Category: Forensics / Steganography; Hard; 100 points.
- Challenge authors: digitalsurf + c.
- Source: user-supplied Ant Tony write-up dated 2026-11-22.
- Scope: authorized CTF practice; publication restrictions unknown, keep private.
- Evidence: reported solution, not independently reproduced. Original artifacts and hashes unavailable.
- Platform acceptance: reported correct by source.

## Observations and successful workflow

The challenge paired beach.jpg and waves.wav with the hint that one is the key to the other. WAV was reported as mono PCM 16-bit, 44100 Hz. Preserve originals and record SHA-256 before analysis when available.

```bash
sha256sum beach.jpg waves.wav
file beach.jpg waves.wav
exiftool beach.jpg waves.wav
sox waves.wav -n spectrogram -x 2400 -y 1025 -z 100 -o waves_spec.png
xdg-open waves_spec.png
# Read password from spectrogram (reported: tideaf7d).
steghide extract -sf beach.jpg -p tideaf7d
file shell.png
exiftool shell.png
zsteg -a shell.png
zsteg -E 'b1,b,lsb,xy' shell.png
```

Reported extraction produced shell.png, 160x96 RGB, 713 bytes. The blue-channel LSB stream yielded the reported accepted flag: `oo{fr0m_s0und_t0_p1x3ls_158b8e3d}`.

## Failed attempts and candidate handling

- WAV metadata: oo{t1d3s_c4rry_s3cr3ts_14f33658}, reported rejected.
- PNG comment: oo{sh3ll_g4m3_w0n_e8af0d64}, reported rejected.
- Binwalk detected zlib at offset 88; extraction did not reveal a useful flag. PNG IDAT normally contains zlib-compressed image data; a signature alone is not proof of a hidden archive.
- Red-channel LSB: oo{b1ts_4nd_b0ttl3s_6a6f7c0d}; submission outcome not documented.
- Blue-channel LSB: reported accepted. Thematic wording is only a prioritization clue, not verification.

## Transferable techniques

1. Paired audio/image files and key-related hints: inspect metadata, then visualize frequency over time using SoX or Audacity. Vary resolution and dynamic range if text is unclear.
2. Use recovered passwords with Steghide on supported JPEG/WAV carriers. Inspect extracted files by signature, not extension.
3. For lossless PNG/BMP payloads, enumerate bit depths, channels, bit order and traversal with zsteg. b1,b,lsb,xy selects one low bit from each blue sample, traversing x first.
4. Re-triage every extracted artifact. Distinguish standard compression from appended or embedded payloads.
5. Track candidate flags and independent evidence; record platform acceptance separately.

## Reusable extraction helper

Requires zsteg and a PNG. This shell snippet extracts a candidate stream, not a verified flag.

```bash
zsteg -E 'b1,b,lsb,xy' shell.png > blue-lsb.bin
strings -a blue-lsb.bin
```

Dependencies: ExifTool, SoX, Steghide, Zsteg; optional Binwalk and strings. Run untrusted artifact analysis in an isolated lab. Commands are transcribed from the source or suggested for reproducibility; not executed on original artifacts here. Obtain originals to verify hashes, spectrogram, extraction and candidate bytes.
