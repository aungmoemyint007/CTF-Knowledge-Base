# CAN Bus Firmware Recovery — ISO-TP / UDS / ZIP

- **Event / challenge:** WolvCTF-style CAN Bus firmware recovery (exact challenge title not supplied)
- **Category / difficulty:** Forensics / unknown
- **Authorization / publication restrictions:** User-supplied CTF artifact; keep this private pending organizer rules
- **Original artifact:** `dist (2).tar.gz` containing `capture.log`; SHA-256: `150705912b84e57d172d2a9fb4cec304945415dfbac328cbae46b09f6fdb5fd2`
- **Recovered artifact:** `firmware.bin`, 8,012 bytes; SHA-256: `4351aba675d0139258a3ef28a88b4d9069e26bcda9d1ae3defcc5a4d98d53fb2`

## Initial observations
- `capture.log` has 4,082 lines in candump-style format: `(timestamp) can0 arbitration_id#hex_payload`.
- Observed arbitration IDs include diagnostic 0x7E0 and response 0x7E8, alongside unrelated traffic.
- Earlier solving session identified UDS over ISO-TP traffic, ZLIB compression and a firmware transfer with rejected/repeated blocks. Those intermediate reassembly outputs were not retained here; treat this as a reported method rather than an independently reproduced CAN reconstruction.

## Detection patterns and underlying concepts
1. **ISO-TP**: PCI high nibble `1` (First Frame), `2` (Consecutive Frame), `3` (Flow Control), `0` (Single Frame); reassemble by arbitration ID, sequence number, and declared payload length.
2. **UDS**: Look for transfer-related services such as RequestDownload (`0x34`), TransferData (`0x36`) and RequestTransferExit (`0x37`); positive response SID is request SID plus `0x40`. Be careful: `0x7F` is a negative response and must not be treated as accepted data.
3. **Ordering/acknowledgement**: Sort by timestamps, preserve ISO-TP session context, and discriminate acknowledged blocks from rejected or retried transfers. Don't concatenate unrelated CAN frames.
4. **Compressed payload / embedded ZIP**: Identify ZLIB stream boundaries, verify decompressed data against size/checksum, and look for `PK\x03\x04` ZIP local-file signatures even when the ZIP is embedded inside a larger binary.
5. **Integrity**: CRC32 and ZIP member CRC validate integrity, not authenticity.

## Verified results (independently rechecked from supplied files)
- Firmware size: **8012 bytes**.
- `binascii.crc32(firmware) & 0xffffffff` = `0x170FB8E9`.
- ZIP local file header begins at **offset 4856** in firmware.
- Python `zipfile.ZipFile(firmware).testzip()` returned `None` (no corrupt members).
- ZIP member: `immo_key.bin`, **32 bytes**.
- Extracted flag: `wctf{Y0U_C4N_D0_1T_9d4427e73ff7}`.
- **Verification status:** Evidence-verified from supplied recovered firmware and original TAR; **not platform-accepted** (no submission record). Exact CAN→firmware solver was not re-run in this entry.

## Reproducible commands (local Kali / Python)
```bash
sha256sum 'dist (2).tar.gz' firmware.bin
tar -tzf 'dist (2).tar.gz'
tar -xOzf 'dist (2).tar.gz' capture.log | head
python3 Solver-Scripts/verify_can_firmware.py firmware.bin
```

## Failed attempts / missed clues
- Earlier attempt reportedly mixed rejected transfer chunks with accepted ones, producing invalid decompression. The exact commands and error output are unavailable, so this failure is not independently reproduced.
- Avoid relying solely on `file firmware.bin`: embedded ZIP signatures may appear far from byte zero.
- Don't interpret a candidate flag as platform acceptance.

## Reusable methodology / prerequisites
Preserve the capture → inspect frame IDs and PCI → group/reassemble ISO-TP payloads → classify UDS requests and responses → retain acknowledged transfer blocks in logical order → detect and decompress the ZLIB stream → verify length/checksum → scan firmware for embedded archive → test ZIP CRCs → extract and validate flag. For exact protocol reconstruction, retain raw frame-to-block mappings, ACK/NRC evidence, block order and decompressor inputs.

## Solver
[`Solver-Scripts/verify_can_firmware.py`](../Solver-Scripts/verify_can_firmware.py) checks firmware CRC, embedded ZIP validity and extracted member. It **does not** rebuild firmware from CAN traffic.

## Related techniques
CAN bus diagnostics, ISO-TP (ISO 15765-2), UDS (ISO 14229), response correlation, ZLIB (RFC 1950), binary carving, ZIP CRC validation.
