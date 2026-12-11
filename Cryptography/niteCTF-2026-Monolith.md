# niteCTF 2026 — Monolith

- Category: Cryptography / Reverse Engineering
- Points: 50
- Author: goosbo
- Status: locally verified (not submitted to scoreboard)
- Flag: `nite{2ba87cda024ebde7d61c00e402f00280}`

## File format
`chal.wrld` begins with a little-endian 32-bit decompressed length and a zlib stream. The raw layout is two 512×512 byte maps, a little-endian record count at 0x80000, and five-byte records `<IB` (voxel index, block type). Voxel index = `(z*512+x)*96+y`.

## Reverse engineering
- `worldgen` is a stripped ELF64 executable. Use `objdump -d -M intel worldgen` and `objdump -s -j .rodata worldgen`.
- 0x4025a0 implements an affine modular PRNG with `P=2**128-159`, `A=0x2d358dccaa6c78a59b6e5d1f3a7c4b21`, `C=0x14057b7ef767814f5851f42d4c957f2d`.
- 0x402530 initializes the direct mode with the world seed XOR domain `0x9b4c2e17a083d5f1`, reduced modulo P (with zero mapped to one).
- 0x401e80 / 0x401f20 generate deterministic candidate coordinates indexed by attempt number. Rejected placements still advance the PRNG.
- 0x40350c–0x403597 encodes the low nibble of the state as an opening direction (two low bits) and the elevation of block 16 (two high bits). The coordinates and complete decoder are in `monolith_solver.py`.
- 44 valid indexed observations were recovered. On a generated example world, 41/41 clean observations matched the known seed. One ambiguous opening was discarded.

## Cryptanalytic method
For state `s_i` and observed nibble `v_i`, `(s_i-v_i)/16` is an integer in `[0,P/16)`. Multiplying by the modular inverse of 16 turns the low-bit leakage into an interval constraint modulo P. Express each state relative to the first observation, construct a lattice from the powers of A and diagonal multiples of P, and target the midpoint of each interval. Use Kannan embedding and LLL with delta 0.99. The embedding scale P/24 recovered the correct state. Reverse the LCG and XOR the domain constant to obtain the seed.

## Reproduce
```bash
unzip 'handout (1).zip'
chmod +x worldgen
python -m pip install sympy
python monolith_solver.py chal.wrld ./worldgen
```

Expected: 44 observations, the flag, and `Verification: decompressed worlds identical`.

## Failed attempts and lessons
- Initial identification of type-18 voxels alone was misleading; the actual leak is the separate pillar decoration and type-16 cap.
- Basic LLL (delta 0.75) plus Babai nearest-plane returned a candidate matching only 15/44 observations; do not treat an approximate lattice solution as a recovered seed.
- Kannan embedding with scale P/16 did not solve; scale P/24 succeeded.
- The compressed files had different SHA-256 hashes, but both decompressed to exactly identical bytes. Compare canonical decoded content rather than compressed representations.

## Reusable detection patterns
- Look for 128-bit arithmetic, multiply-and-carry chains, and pseudo-Mersenne modular reduction (here the constant 159).
- Find direct seed-derived PRNG domains that bypass cryptographic hashing.
- Identify procedural geometry or metadata leaking partial state bits; preserve attempt indices when placement rejects samples.
- For truncated modular LCGs, transform LSB constraints using a modular inverse and solve a bounded-distance lattice problem. Try embedding scales and verify every observation.
- Regenerate the challenge data as an independent end-to-end validation.

## Evidence and reproduction audit — 2026-12-11
- Authorized CTF handout; private repository only. Original binary and world files are not committed.
- SHA-256 handout ZIP: `f915ab9f8225c49bee23968239d1b62fd9604d03f1c9327b0f7b527ee5b67ca3`
- SHA-256 chal.wrld: `25ba7a554af690b12e69265a3ed34700eee15ab8ee3998fc856e8ecf9ba5fb0f`
- SHA-256 worldgen: `b100713fa655866164c613632890d7de7edf17d6e513be79b5d366c94f959a14`
- Re-run with SymPy 1.14.0 returned 44 observations and the same flag; decompressed worlds identical. Platform acceptance remains unknown.
- [Solver](../Solver-Scripts/monolith_solver.py). Run using the original handout in an isolated CTF environment. No public release authorized.
