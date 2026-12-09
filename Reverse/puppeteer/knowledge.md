# Decoy validation and anti-debugging
- Treat flag-shaped strings and successful decoding as candidates, not proof.
- Inspect actual reachable validation paths and success conditions; examine ptrace and INT3 handling.
- Xorshift32 shifts 13, 17, 5 are useful recognition clues but may belong to a decoy.
- Distinguish file offsets from virtual addresses using readelf -SW and objdump -d.
- Reverse arithmetic modulo 256 and XOR in inverse order; bound reads and validate lengths.
- Record rejected candidates and scoreboard acceptance separately.
- Prefer static analysis of unknown binaries. Challenge-specific offsets and keys are not portable.
