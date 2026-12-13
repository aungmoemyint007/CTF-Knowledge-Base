# Disassembly — the right tool per format

Goal: recover the **win condition**, the **state variables**, and the **control flow** that leads to the flag. You rarely need a full decompile — you need those three.

**Golden rule:** match the tool to the format. `objdump` is great for ELF and *useless on Mach-O*. Reaching for the wrong one wastes the first 10 minutes.

| Format | Primary | Fallback | Decompiler |
|---|---|---|---|
| ELF (x86-64/arm/…) | `objdump -d -M intel` | `gdb`, `r2` | ghidra, IDA, Binja |
| Mach-O (arm64/x86) | **`radare2`** | `otool` (macOS only), LLVM `llvm-objdump` | ghidra, Hopper, IDA |
| PE (Windows) | `radare2`, `objdump` (mingw) | — | ghidra, IDA, x64dbg |
| managed (.NET/JVM/py) | — | — | ILSpy/cfr/decompyle3 (near-source) |

Available here: `objdump` (GNU binutils), `radare2`/`r2`, `gdb`. `llvm-objdump` may be absent. Check `scripts/triage.sh` output.

---

## ELF — objdump (always works)

```bash
objdump -d -M intel ./chall > /tmp/dis.asm      # Intel syntax, full disassembly
# stripped? list functions by section, find main via _start → __libc_start_main's 1st arg
objdump -d -M intel ./chall | grep -A40 '<_start>:'   # main is loaded into rdi before __libc_start_main
objdump -d -M intel -j .text ./chall            # just code
objdump -s -j .rodata ./chall                   # dump const data (encrypted flag blobs live here)
readelf -x .rodata ./chall                      # hex dump a section
```

**Finding `main` in a stripped PIE ELF:** `_start` does `lea rdi, [rip+X]  # main` right before `call __libc_start_main`. That `X` is main. (In the cat-sim solve, all logic was one big function in `.text` starting right after `_start`.)

**Dispatch tables** (menu handlers): look for `cmp eax, N` ladders or an indirect `jmp [table + rax*8]`. Decode the table from `.rodata`.

---

## Mach-O — radare2 (objdump will refuse it)

```bash
r2 -q -e scr.color=0 -c 'aaa; afl' ./chall            # analyze + list functions
r2 -q -e scr.color=0 -c 'aaa; s main; pdf' ./chall    # disassemble main (colorless → pipe-friendly)
r2 -q -e scr.color=0 -c 'aaa; s main; pdf' ./chall > /tmp/dis.txt   # save it, read the file
r2 -q -c 'iS' ./chall                                 # sections (vaddr/paddr/perm)
r2 -q -c 'iz' ./chall                                 # strings in data sections
r2 -q -c 'izz' ./chall                                # strings in the whole file
r2 -q -c 'axt @ 0xADDR' ./chall                       # xrefs TO an address (decoy check!)
r2 -q -c 'pxq 0x60 @ 0xADDR' ./chall                  # hexdump 0x60 bytes as qwords
```

Tips that saved time on the dog-sim solve:
- **`-e scr.color=0`** — always, when saving to a file; ANSI codes make `sed`/`grep` unreadable.
- Save `pdf` to a file and read it with the file tools rather than scrolling terminal color spew.
- r2 mislabels the GOT page as `reloc._DefaultRuneLocale` — those `adrp x8, …; add x8, 0xNN` are just **direct data addresses** in `__DATA_CONST.__const`, not indirections. Only `ldr x8,[x8, off]` through the GOT is a real indirection.

---

## arm64 asm — the 30-second reading guide

You'll read a lot of arm64 in Mach-O challenges. What matters for logic recovery:

```
mov/movk/movz w8, #imm         build a 32-bit constant (movk shifts in the high half)
add x0, x0, 0xNN ; adrp x0, …  compute an address (adrp = page, add = offset) → often a string/const
ldr/ldrb/str/strb              load/store (b = byte). [x8, w22, sxtw 3] = x8 + w22*8
cmp / cbz / cbnz / tbz/tbnz    compare & branch (cbz=branch if zero, tbnz=test bit)
csel / csinc / cset            conditional select — the compiler's if/ternary. WATCH THESE for state machines
ccmp Wn, #imm, #nzcv, cond     conditional compare — CHAINED GATES (see below)
madd / mul / eor / ror         arithmetic; eor=xor, ror=rotate — hash/crypto tells
bl sym.imp.printf              call an imported libc function (the hook points for emulation)
```

### `ccmp` chains = compound win gates (critical)
A long run of `ccmp Wn, #imm, #nzcv, cond` is the compiler encoding `A && B && C && …`. Each `ccmp` conditionally does `cmp Wn,#imm` **if** the prior condition held, else forces flags to `#nzcv`. The `#nzcv=0` case is a strict AND link; a `#nzcv=4` (Z=1) link creates an OR/relaxation. **Hand-decoding these is error-prone** — read them well enough to know *which variables* are checked and their target immediates, then let the emulator tell you which condition actually fails (see `playbooks/emulation.md` introspection).

Example from dog-sim's finale gate (all must hold): fetch-count==1, bark==1, sit==1, zoom==0, eat==1, speak==2, score==0x37, w24==4, letters==0x13, bond==0x18, energy>0x14, combo-state>2, mistake-flag==1 — then two rolling-hash equalities. That's the entire win condition, readable straight off the `ccmp` ladder.

### csel state machines
`cmp w22,#1; csel w8,…,eq; cmp w22,#2; csel w22,w22,w8,eq` is a hidden state machine (dog-sim's "combo"). Decoding the transitions by hand is possible but slow; **trace it in the emulator** — hook the end-of-turn PC and print the state each step to recover the transition table empirically.

---

## x86-64 asm — quick tells

```
lea rdi, [rip+X]      # STR/const address (RIP-relative) — the printf arg / flag blob
mov / movabs          # load immediate (movabs = full 64-bit const, often a magic number)
cmp / test + jz/jne    # branches
imul / xor / shr / rol # arithmetic; the crypto/hash tells
call <plt stub>        # libc call (hook point)
```

The cat-sim keystream used `imul eax, r15d, 0x11`, `xor eax, 0xc47b4cd0`, `shr/xor/imul` (a SplitMix/Murmur-style finalizer) — recognizable as a hash mixer by the shift-xor-multiply pattern. See `crypto-in-rev.md`.

---

## gdb — dynamic truth (when you CAN run it)

```bash
gdb -q ./chall
b *main+0xNN            # break at a gate
run <<< $'input\n'      # scripted stdin
info registers          # read state at the gate
x/16xw $sp              # dump stack vars
p $eax
# headless / batch:
gdb -q -batch -ex 'b *0xADDR' -ex 'run' -ex 'info reg' -ex 'x/8xg $sp' ./chall
```

For binaries you can't run, the emulator (`emu_template.py`) is your gdb — it gives register/stack introspection at any PC without a native process.
