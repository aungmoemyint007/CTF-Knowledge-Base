# Static reverse engineering patterns
- Inspect ELF sections and permissions with readelf -SW; unusual executable sections warrant inspection.
- Recognize FNV-1a and LCG constants as hypotheses, not proof of algorithms.
- Look for anti-debugging checks such as TracerPid.
- Prefer offline analysis of encrypted code to executing unknown binaries.
- Reverse XOR and modular arithmetic in reverse operation order; check byte bounds.
- Distinguish challenge-specific offsets and keys from general techniques.
- Verify extracted bytes against original evidence; scoreboard acceptance is a separate check.
