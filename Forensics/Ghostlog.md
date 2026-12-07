# Ghostlog · 250 · Binary forensics

Run `python Solver-Scripts/ghostlog.py c10_ghostlog_event_open_01.bin`.

Input SHA-256 `9dbd7d977ca991804d63e17159d5df6b3ee4568217a7348f5450ad82497225f5`.

All four frames passed CRC32 over type, eight nonce bytes, big-endian uint16 length and payload. The stored CRC is big-endian. Inspect metadata frames before guessing keys. Type 2 gives the exact hash recipe. Including the final four header bytes in the seed produced garbage.

Use bytes [12,28), the target nonce and the literal ghostlog-redact-v1 followed by a big-endian uint32 counter. Concatenate raw SHA-256 blocks 0 and 1 and XOR the first 54 bytes with frame DE. Exported seed material makes this masking reversible.

Local result matched the entire expected field. Platform acceptance unknown.

`cockpit-clearance-token: HVM{18b1f6977e1da5acbbc05632}`