# invented-word

[OpenPandora HVM handout](https://ctf.openpandora.tech/hvm/handout/invented-no) · Forensics · 150 points. Private notes omit team data.

ZIP SHA-256 `baa25fd655f0ea6638124500b38ffcadab63a7b6b5dd6000300f05b415cbe045`

## Reproduce

Run `python Solver-Scripts/hvm_invented_word.py invented-no.zip` with Python 3. It prints the team token.

## Evidence

clip_032.wav contains 24,000 mono 16-bit PCM samples at 8 kHz. Like The ER Card, this carrier uses a length followed by payload bits. Parse WAV frames and take bit zero of each little-endian sample. Pack in time order, most significant bit first. The first two bytes are 00 1d, giving 29 bytes. Samples 16 through 247 encode one HVM token with 24 hexadecimal characters. Repacking matches all 248 source bits. Platform acceptance is unknown.

## Reuse

The speech clue can distract from sample parity. The first parity test succeeded. Reading every byte would interleave high bytes, and reading beyond the declared length adds noise. Preserve original PCM because resampling can destroy parity. Check length bounds and adapt the token pattern for other events.
