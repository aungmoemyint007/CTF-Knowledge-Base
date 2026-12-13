# Solve Log

## 2026-07-23 - HILLarious

- Class: CHECKED/COMPUTED file recovery; encrypted data is recoverable from metadata.
- Format/arch: UPX-packed ELF x86-64 PIE, dynamically linked after `upx -d`.
- Gate/algorithm: `SNAR` header stores an 8-byte timestamp, original size, and version. The timestamp is hashed with FNV-1a, XORed with `0xdeadbeefcafebabe`, used as an 8-byte XOR key, and mixed into a 2x2 Hill matrix modulo 256.
- Technique: Unpacked with UPX, reversed the encrypt-only path, derived the per-file key from each header timestamp, XORed ciphertext first, then inverted the 2x2 matrix modulo 256 and trimmed to the stored original size.
- Result: `HTB{h1ll_crypt0syst3m_1s_v3ry_int3rr3st1ng!!!}`.
- Reusable takeaway: For ransomware-style rev challenges, inspect ciphertext headers before brute force. If metadata seeds the cipher and is stored with the file, recovery may be deterministic even without the original encrypt-time environment.
- Solver: `C:\Users\gh0st69\Documents\Codex\2026-07-23\kal\work\solve_hillarious.py`.

## 2026-08-08 - Meowvelous Shop

- Class: CHECKED; a 9-byte membership ID reaches a hidden flag-print path.
- Format/arch: stripped non-PIE ELF x86-64 with intentionally malformed section metadata and exception-driven control flow.
- Gate/algorithm: the membership ID is processed in reverse exception-unwind order with opcodes `5,8,3,6,7,1,5,2`, then checked by two 64-bit conditions. The accepted ID is `N0Fl4gY37`.
- Technique: use GDB to capture the per-step seeds/state, then model the stream state with a 4+4 meet-in-the-middle search. Crucially, retain `(seed + value) ^ seed` exactly: it cannot be simplified to `value` because addition carries matter.
- Result: `scriptCTF{bu5y_c47_unw1nd1ng_fr0m_h15_5h1f7_@_7h3_5h0p_465d0f2585d4}`.
- Reusable takeaway: When an apparent resource grind is the only visible route, trace PLT/GOT resolution and all call sites before accepting it. Here a redirected `printf` PLT target entered the `flag.txt` reader directly.
- Solver: `C:\Users\gh0st69\Documents\Codex\solved-challenges\rev-ctf\solve_membership.cpp`.

## 2026-08-08 - mc-checker-2

- Class: CHECKED; Minecraft redstone-circuit reversal.
- Format/arch: Minecraft Java 1.20.1 save (paletted MCA region chunks), no native binary or datapack.
- Gate/algorithm: 40 levers feed a redstone checker. The satisfying lever state in increasing-X order is `1010001001101110110011000010111011001110`; the panel’s bit order is right-to-left.
- Technique: recover the physical switch vector from the gate network, reverse it, and decode five ASCII bytes. Confirmed by driving a local vanilla 1.20.1 server with real player-like lever activations: both output lamps illuminate.
- Result: `scriptCTF{st3vE}`.
- Reusable takeaway: For redstone checkers, never treat a gate’s local inversion mask as the target. Verify a candidate on live redstone and account for its physical bit ordering.
- Solver: `C:\Users\gh0st69\Documents\Codex\solved-challenges\rev-ctf\mc-checker-2\solve.py`.
