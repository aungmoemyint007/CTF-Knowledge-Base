---
name: rev-ctf
description: Reverse-engineer authorized CTF binaries across ELF, Mach-O, PE, and cross-arch targets. Use for rev, crackme, keygen, hidden-flag, VM, runtime-decryption, or supplied binary tasks. Prefer the fast $rev-ida-debug pipeline when IDA MCP is available: first ask the user to load the exact binary and reply ready, then use IDA with r2/GDB/GEF/pwndbg fallbacks. Includes triage, emulation, solving, and solve-logging workflows.
---
# rev-ctf

Reverse engineering, loop-driven. The goal is never "open it in a disassembler" — it is **recover the exact condition that produces the flag, then drive the binary (or a model of it) to that condition and print it**, leaving behind a clean, re-runnable `solve.py`.

> **Fast failure routing:** for confusing static output, runtime crashes, or a solver that fails, use `$rev-ida-debug`. It begins with a mandatory IDA load handshake, then runs SURVEY → ANCHOR → TRACE → MODEL → PROVE → SOLVE. Use r2/GDB as the quick CLI fallback.

> Scripts live in `scripts/` and are the fast path. `triage.sh` fingerprints a target in one shot; `emu_template.py` is a Unicorn harness for binaries you can't natively run; `hash_invert.c` inverts 32-bit rolling hashes by meet-in-the-middle; `brute_harness.py` drives the emulator to search inputs and introspect the win gate.

---

## 0. Before anything: scope

CTF challenge, your own crackme, or an authorized engagement only. If a "target" is someone else's shipping software you were asked to crack for redistribution/piracy, stop and ask. Everything below assumes a challenge binary you were given.

---

## 1. Mental model — where does the flag live?

Rev flags come in exactly three shapes. **Identify which one before touching a disassembler** — it decides your whole approach.

```
STORED     the flag bytes exist in the binary/memory → find + read them.
           (strings, embedded resource, single xor, base64). Fastest. But BEWARE DECOYS.
CHECKED    the binary compares your input to a secret → recover/bypass the check.
           (strcmp, keygen algorithm, serial validator). You reverse the check or invert it.
COMPUTED   the flag is DERIVED at runtime from correct state → reach that state.
           (game sim you must "win", keystream cipher keyed by your choices, VM that
            decrypts on the right trace). You cannot grep it — you must satisfy the logic.
```

Say it as one sentence before coding: *"Mach-O arm64 game sim, flag is COMPUTED — a keystream XOR keyed by the exact 6-move sequence + two rolling-hash locks; I can't run it on Linux so I'll emulate and brute the moves."* That line is the whole solve.

### The decoy rule (learned the hard way)
A plaintext `flag{...}`-looking string in `strings` output is **guilty until proven innocent**. Real challenges plant `bonco{almost_the...}` / `almost{}` / partial flags that are loaded on a *dead* code path. If the flag format is `bronco{` and you see `bonco{`, that's a taunt. Confirm any candidate by finding the code that *prints* it and checking the branch is reachable. The real flag is usually **COMPUTED elsewhere**.

### Decision tree

```
Just got the file?              → scripts/triage.sh ./chall        (file, arch, strings, format, protections)
Flag string visible?            → verify it's not a decoy (find the printing xref)  → reference/triage.md
Need to read the code?
  IDA MCP available             → ask the user to load the exact binary in IDA, then use `$rev-ida-debug`
  ELF x86-64/x86                → objdump -d -M intel; r2/GDB when faster
  Mach-O (arm64/x86)            → radare2 (objdump CAN'T read Mach-O!)  → reference/disassembly.md
  .NET / Java / Go / Python     → format-specific decompiler            → reference/formats.md
Can you RUN it?
  yes  (native arch/OS)         → run with crafted stdin; brute the input     → playbooks/solving.md
  no   (wrong arch/OS, e.g.
        Mach-O on Linux)        → EMULATE with Unicorn (cp scripts/emu_template.py) → playbooks/emulation.md
Logic is a state machine/game?  → map counters, gates, win condition   → playbooks/static-recon.md
Flag is hash/checksum-gated?    → identify the hash, invert it          → reference/crypto-in-rev.md + scripts/hash_invert.c
Stuck on WHICH input wins?      → emulator brute + gate introspection    → scripts/brute_harness.py
```

---

## 2. Triage (always first)

```bash
scripts/triage.sh ./chall
```
One screen: `file` output (arch, ELF/Mach-O/PE, PIE, stripped, static/dynamic), interesting `strings` (flag formats, format strings, libc imports, crypto constants), section list, and the **can-I-run-this** verdict (host arch vs binary arch). Read `reference/triage.md` for how to read it.

**The single most important question triage answers:** *can I execute this binary as-is?* If binary arch ≠ host arch (or Mach-O on Linux, PE on Linux without wine), you're in **emulation territory** — jump to `playbooks/emulation.md` early, don't waste time on `chmod +x`.

---

## 3. The primitives cheat-sheet (what you see → what to do)

| What you observe | Approach | Where |
|---|---|---|
| Plaintext flag in `strings` | Verify printing xref is live; suspect a decoy | reference/triage.md |
| `strcmp(input, "SECRET")` / embedded constant | Read the constant; done | reference/disassembly.md |
| Byte-by-byte transform then compare | Invert the transform (keygen) | playbooks/static-recon.md |
| Flag XORed/decrypted with a runtime key | Recover the key from state; replay the crypto in Python | reference/crypto-in-rev.md |
| Game/sim with "win" message | Map state vars → find the win gate → satisfy it | playbooks/static-recon.md |
| `if (hash(input)==0x…)` branch | Identify hash (FNV/CRC/xxhash), invert or MITM | scripts/hash_invert.c |
| Rolling hash accumulated over choices | It's an order-lock; brute the order via emulation | scripts/brute_harness.py |
| Binary won't run (arch/OS mismatch) | Unicorn emulation, hook libc | playbooks/emulation.md |
| VM/bytecode interpreter | Recover the ISA, write a disassembler for the bytecode | playbooks/static-recon.md |
| Anti-debug / packing | Note it, unpack/patch, or emulate past it | reference/gotchas.md |

---

## 4. Two things that repeatedly unlock modern rev

### (a) When you can't run it — emulate (Unicorn)
The highest-leverage skill in this pack. A Mach-O arm64 binary on a Linux box is not a dead end: map its segments, **hook the libc stubs** (`puts`, `printf`, `fgets`, `atoi`, `strlen`, `snprintf`, …), feed scripted stdin, and you have a fully controllable model. From there you can brute inputs and *introspect internal state at any PC* (registers + stack), which native execution never gives you. `scripts/emu_template.py` is a working arm64 harness; `playbooks/emulation.md` covers the ABI traps (Apple varargs on the **stack**, chained-fixup pointer rebasing, GOT/rune-table setup).

### (b) When a hash gates a branch — invert it, don't guess
`if (fnv1a(input) == 0x9f58d866)` looks unbreakable but 32-bit rolling hashes (FNV-1a, CRC32, djb2, xorshift/splitmix mixers) are **invertible or MITM-able**. Recognize the constant (`0x01000193`=FNV prime, `0x811c9dc5`=FNV init, `0x9E3779B9`=golden ratio/xorshift, `0x2545F4914F6CDD1D`=splitmix64) → invert. For a fixed-length lowercase preimage, meet-in-the-middle with a `2^32`-bit (**512 MB**) bitset finds one in seconds (`scripts/hash_invert.c`). **Key insight:** if the hash has many collisions at the required length, the *content is irrelevant* — any preimage satisfies the check.

---

## 5. Worked example — `cat-sim` + `dog-sim` (game-sim, COMPUTED flag)

Two challenges from the same series; the whole pack is drawn from them.

**cat-sim-linux** (ELF x86-64, stripped, PIE — *runnable*):
- `strings` shows `bonco{almost_the…}` → **decoy** (loaded on a dead path at a fake branch).
- The real flag is COMPUTED: a SplitMix-style keystream XOR over a `.rodata` blob, keyed by a hidden register whose value is fixed **only if you play the exact winning moves**.
- Reversed the state counters from `objdump`: win gate = no invalid choices, 3×Talk + 1×Scratch + 1×Eat (score 45), and talk-input total length == 32. The key derived to a constant → the decrypt produced `bronco{fluffy_baby}`.
- **Solve = just run it** with the crafted stdin. Runnable binaries: don't emulate, *drive*.

**dog-sim-mac** (Mach-O arm64 — *NOT runnable on Linux*):
- `objdump` refused it → **radare2** for the disassembly.
- COMPUTED flag behind a giant `ccmp` gate: exact 6-move sequence, two rolling-hash locks (`var_60h==0x740a8a98`, `w23==0xf5d38524`), a hidden **combo state machine** (tag chain 1→2→3→4), and a **FNV-1a-gated** speak (`==0x9f58d866`).
- Couldn't run it → **Unicorn emulator** (`emu_template.py`) with libc hooks + Apple-ABI varargs + chained-fixup rebasing. Ran the game headlessly.
- Added a **finale introspection hook** (dump regs+stack at the gate PC) to read exactly which of the ~13 gate conditions each candidate satisfied → converged the move order by scoring.
- The FNV lock needed a 12-letter preimage → `hash_invert.c` MITM found one in seconds; collisions meant the *word didn't matter*, only its length + hash.
- Emulator brute over move orderings printed the flag: `bronco{mans_best_friend}` from **Fetch, Sit, Bark, Speak(12-letter), Eat, Speak("gremlin")**.

Four traps these teach (all in `reference/gotchas.md`):
1. **Decoy strings** — `bonco{` vs `bronco{`; always find the live printing xref.
2. **objdump can't read Mach-O** — reach for radare2/LLVM tools on Apple binaries.
3. **Apple arm64 varargs go on the stack**, not x1–x7 — a printf/snprintf hook that reads registers prints garbage.
4. **Chained fixups** — Mach-O GOT/const pointers are encoded (`0x0010000000001b52`), not absolute; rebase as `base | (raw & 0xffffffff)` before use.

---

## 6. Loop discipline

```
triage → classify (STORED/CHECKED/COMPUTED) → read the win condition → model it → drive to it → verify flag
```

- **Prefer driving over solving-by-hand.** If it runs, feed it input. If it doesn't, emulate it. A 3700-byte `ccmp` gate is faster to *satisfy by search* than to decode by hand — but you still read enough to know the input space.
- **Introspect, don't guess.** The emulator lets you dump registers/stack at the exact gate PC. Use it to see *which* condition fails, then fix that one variable. Blind brute is a last resort.
- **Recognize crypto by its constants** before trying to brute it. A named algorithm (FNV, xorshift, TEA/XXTEA, RC4, ChaCha) is invertible or replayable in 20 lines of Python — reversing the asm by hand is the slow path.
- Keep constants (gate targets, key derivations, magic numbers) **named at the top of `solve.py`**, not inline.
- Re-run the final `solve.py` from clean to confirm it deterministically prints the flag.

---

## 7. Bank the lesson (MANDATORY — do this the moment the flag drops)

Solving is only half the value; the other half is **growing this skill**. The instant a challenge is solved, before moving on:

1. **Append an entry to `solve-log.md`** using the template there — class (STORED/CHECKED/COMPUTED), format/arch, the gate, the technique that cracked it, *what was new or cost time*, the reusable takeaway, and the `solve.py` path.
2. **Fold each generalizable lesson into the right file**, so next time it's automatic:
   - a silent time-sink or footgun → `reference/gotchas.md`
   - a format/ABI/tooling fact → `reference/formats.md` / `reference/disassembly.md` / `reference/triage.md`
   - a crypto recognition/inversion recipe → `reference/crypto-in-rev.md`
   - a new technique or cleaner recipe → the matching `playbooks/*.md`
   - a reusable snippet → a `scripts/*` helper (with a comment on *why*)
3. **If a script had a bug or a sharp edge, fix the script** — don't just note it. (`emu_template.py` grew its Apple-varargs and chained-fixup handling exactly this way.)

Rule of thumb: if you said "ah, *that's* the trick" or "that wasted 20 minutes", it belongs in a file. A solve that teaches nothing new still gets a one-line log entry. Never skip this — a lesson not written is a lesson re-paid.

### Detailed writeup (MANDATORY)

Alongside the solver and `solve-log.md` entry, save a detailed `writeup.md` for every solved challenge. Write it as a clean reversal narrative: what the binary really did, how you proved it, and how the solver reaches the win condition.

Minimum writeup shape:

1. `Summary` — format/arch, flag class (STORED/CHECKED/COMPUTED), and the final path to the flag.
2. `Triage` — what file/strings/runtime facts shaped the approach.
3. `Reconstruction` — the key functions, state machine, or check logic that mattered.
4. `Solve strategy` — why you chose direct execution, emulation, brute force, inversion, or patching.
5. `Critical pivots` — decoys, ABI traps, hidden state, or gate conditions that cost time.
6. `Solver details` — constants, hooks, brute-force space, or inversion logic needed to replay the solve.
7. `Lessons learned` — reusable reversing patterns and tooling takeaways.

Keep it evidence-first. The reader should be able to follow the real logic without reopening IDA or rebuilding your whole thought process.

### 8. Clean state (MANDATORY)

After saving the solver and lesson, reset for the next challenge:

1. Preserve the canonical solver, solve log, and intentional IDA/r2 notes only.
2. Remove or quarantine core dumps, debugger transcripts, temporary emulation memory maps, brute-force output, and generated junk.
3. Close GDB/r2/IDA sessions when finished; save the IDB only when its annotations are intentional and reusable.
4. Do not copy secrets, tokens, shell history, or challenge-only credentials into references or shared skill files.

---

## Layout

```
rev-ctf/
├── SKILL.md                     ← you are here
├── solve-log.md                 lessons banked from every solve (UPDATE AFTER EACH WIN — §7)
├── reference/
│   ├── triage.md                file/strings/format ID, PIE/stripped, decoys, run-vs-emulate call
│   ├── disassembly.md           objdump (ELF) / radare2 (Mach-O) / gdb recipes, dispatch tables
│   ├── formats.md               ELF vs Mach-O vs PE, chained fixups, GOT/PLT/stubs, .NET/Go/JVM
│   ├── crypto-in-rev.md         recognize FNV/CRC/xorshift/splitmix/TEA/RC4; invert & MITM
│   └── gotchas.md               the silent killers (decoys, Mach-O objdump, Apple varargs, fixups)
├── playbooks/
│   ├── methodology.md           the classify→model→drive loop in depth
│   ├── static-recon.md          reversing logic: win gates, state machines, keygens, VMs
│   ├── emulation.md             Unicorn harness: libc hooks, ABIs, introspection, when to emulate
│   └── solving.md               run-it, brute-force, constraint-solve, verify
└── scripts/
    ├── triage.sh                one-shot fingerprint + run-vs-emulate verdict
    ├── emu_template.py          Unicorn emulator skeleton (arm64/x86) w/ libc hooks + introspection
    ├── hash_invert.c            32-bit rolling-hash meet-in-the-middle preimage finder (FNV etc.)
    └── brute_harness.py         emulator-driven input search + finale/gate state capture
```

Authorized targets only. Classify the flag, model the check, drive to the win, capture it, leave a clean script.
