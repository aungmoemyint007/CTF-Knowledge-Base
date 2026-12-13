# Solve log — lessons banked from every pwn we finish

**Ritual:** the moment a challenge is solved (flag in hand), before moving on, add an entry here.
This is how the skill grows — `gotchas.md`, `glibc-internals.md`, and the playbooks are all
harvested from these entries. If a lesson is general, also fold it into the right reference file.

Template (copy this block, newest on top):

```
## <name> — <ctf/source>, <date>
- **Class:** heap | stack | fmt | seccomp-orw | ... (glibc x.y, protections)
- **Bug:** the exact flaw (one line)
- **Primitive:** what the bug gave (UAF r/w, overflow, %n, ...)
- **Chain:** leak → corrupt → control → win (terse)
- **What was new / cost time:** the non-obvious thing, the wrong turn, the fix
- **Reusable takeaway:** the sentence future-me needs → folded into <file> as <what>
- **Artifacts:** path to exploit.py
```

---

## void — HTB-style, 2026-07-10
- **Class:** stack, glibc 2.31, Partial RELRO + NX, **No PIE, No canary**
- **Bug:** `vuln` does `read(0, rbp-0x40, 0xc8)` — 200 bytes into a 64-byte buffer → linear stack BOF, ret at offset **72**.
- **Primitive:** clean saved-return control; but the only imported/PLT func is `read` (no puts/write) → **no leak function**.
- **Chain:** no-leak → **ret2dlresolve**. Stage1: `read(0, bss, 200)` writes pwntools `Ret2dlresolvePayload` (fake Elf64_Sym/Rela/str for `system("/bin/sh")`) into bss@0x404500. Stage2: `pop rdi=&"/bin/sh"; ret` then jump to **PLT0** (0x401020) with `reloc_index` → resolver calls `system("/bin/sh")` → shell → `cat flag.txt`.
- **What was new / cost time:**
  1. **pwntools couldn't auto-set rdx** for `rop.read(...)` (`Could not satisfy setRegisters rdx`) — this libc/binary has no `pop rdx` and pwntools wouldn't wire the `__libc_csu_init` `mov rdx,r14` path. Hand-rolled instead.
  2. **rdx is free** — on return from `vuln`, `rdx` is still `0xc8` (glibc's `read` wrapper leaves the syscall count reg intact and `leave` doesn't touch it), so stage-1 `read` needs **no rdx setup at all** — just `pop rdi`/`pop rsi;pop r15` + `read@plt`. This dodged the 8-byte-over-budget ret2csu chain (208 > 200).
  3. **Stage-1 read blocked & ate shell input** — `read` wanted the full 200 bytes (rdx=200) but the forged struct is only 96; it then consumed the interactive `cat flag.txt` too → EOF. Fix: `send(dl.payload.ljust(200,b"\x00"))` so read returns at once.
  4. **Forgot rdi for the resolved call** — the manual PLT0 path calls `system` with *current* registers; must `pop rdi = &"/bin/sh"` (string lives inside the forged payload, here DATA+88) right before PLT0. `rop.ret2dlresolve()` does this for you, but hand-rolling doesn't.
- **Reusable takeaway:** *No-leak + no-PIE + Partial-RELRO + only `read` imported ⇒ ret2dlresolve. And when the vuln is `read()`, `rdx` is already the read count on return — reuse it to save a whole ret2csu block. When hand-rolling the PLT0 resolve, set `rdi` to the in-payload `/bin/sh` yourself.* → folded into `gotchas.md` and `stack.md`.
- **Artifacts:** `/home/gh0st69/challenge/exploit.py`

## dead_library — UITCTF-style, 2026-07-09
- **Class:** heap, glibc 2.35, Full RELRO + PIE + canary + **seccomp ORW**
- **Bug:** `clone` `memcpy`s the whole 0x38 struct incl. the freed-flag → free the original, keep a live dangling handle = **UAF read + write**.
- **Primitive:** UAF → tcache poisoning (safe-linked) → arbitrary alloc → arbitrary write.
- **Chain:** heap leak (safe-linked fd of freed 0x110) → libc leak (unsorted fwd ptr of freed 0x430) → stack leak (poison 0x110 → `&environ`, show) → poison onto **main's saved-rbp** (`*environ - 0x128`, 16-aligned) → write ORW ROP → menu **8=quit** returns into it → `openat("flag.txt")/read/write(1)`.
- **What was new / cost time:**
  1. **Fixed-length read desync** — the 24-byte title field + exact-length `edit` content read must use raw `send` (`sa`), not `sendline` (`sla`); one wrong `sla` put the flag pointer 8 bytes off and printed garbage.
  2. **Frame-collision self-kill** — poisoning onto `edit`'s *own* saved return crashed on `add`'s return (tcache `e->key=0` + the write hit the allocator's live frame). Fixed by targeting **main's** frame (off the alloc path) and triggering via quit.
  3. **2.35 alignment check** — `unaligned tcache chunk detected`; had to target the 16-aligned saved-rbp and let the prologue slide the ROP to rbp+8.
  4. **tcache count desync** after a hand-poison — rebuilt the bin (free known chunk + original) before the second poison.
  5. Tooling: `pop rdx ; ret` doesn't exist in this libc → `pop rdx ; pop rbx ; ret`. Naive byte-scan of `\x5a\xc3` gives a mid-instruction false positive — must use real disassembly (ROPgadget). `gdb.debug()` needs a terminal → used headless `gdb -batch -x` + scripted stdin to measure the `environ→main` offset.
- **Reusable takeaway:** *When hooks are gone (2.34+) and seccomp blocks execve, the reliable finisher is: tcache-poison onto a saved return that is NOT on the allocation path (main's, via quit), write an ORW chain, return into it.* → folded into `gotchas.md` (#1,#2,#3,#4,#5,#10,#11), `glibc-internals.md` (2.35 row), `seccomp-orw.md`, and `scripts/orw_rop.py` (gadget resolution).
- **Artifacts:** `~/dead_library_dist/ex.py`, `~/dead_library_dist/ex_using_skill.py`
## corroded_crown - HTB-style, 2026-07-24
- **Class:** heap, glibc 2.31-era, Full RELRO + PIE + canary, bundled libc with `__free_hook`.
- **Bug:** `destroy_relic` frees the chunk and clears only the active marker; `inspect_relic` and `inscribe_relic` never check that marker, so pointer+size stay usable after free.
- **Primitive:** UAF read/write on freed heap chunks.
- **Chain:** free 0x500 chunk -> stale inspect leaks unsorted `main_arena+0x60` (`libc = leak - 0x1ecbe0`) -> free two 0x40 chunks into tcache -> UAF-write tcache fd to `__free_hook` -> allocate over hook -> write `system` -> free chunk containing `cat flag.txt` -> flag.
- **What was new / cost time:** PowerShell/WSL quoting around a path with a space ate several inline Python attempts; using a small helper script was faster and safer. Also remembered tcache count: poison a two-entry list, not a single freed chunk, so count remains positive for the target allocation.
- **Reusable takeaway:** If active/free state is separate from pointer+size, audit every handler for the marker check; stale size plus stale pointer can give both unsorted leaks and tcache poisoning. For pre-safe-linking tcache, use a two-entry bin when poisoning a fake next pointer.
- **Artifacts:** `C:\Users\gh0st69\Documents\Codex\solved-challenges\pwn-ctf\corroded-crown\exploit.py`
## the_emptiness_machine - HTB-style, 2026-07-24
- **Class:** FSOP / FILE corruption, glibc 2.39, Full RELRO + PIE + NX, no canary.
- **Bug:** `scanf("%40s", stdout)` and `scanf("%224s", stderr)` write user-controlled bytes directly into libc `FILE` objects.
- **Primitive:** stdout FILE corruption gives libc leak; stderr FILE corruption gives exit-time FSOP control.
- **Chain:** corrupt stdout flags/pointers -> next `printf` leaks libc data -> `libc = leak - 0x1bd4a0` -> overwrite stderr with fake wide-data and fake wide vtable -> `_IO_flush_all` calls `_IO_wfile_overflow` -> `_IO_wdoallocbuf` calls fake `__doallocate = system` with `rdi = stderr` -> `system("dash")` -> send `cat flag.txt; exit`.
- **What was new / cost time:** The first leaked pointer was misidentified as `0x2054a0`; core evidence showed the actual stream address and corrected the leak constant to `0x1bd4a0`. Also, `/bin/sh` as the FILE prefix set forbidden `_flags` bits; `dash` starts with a flag-safe byte and still yields a shell.
- **Reusable takeaway:** For `%s`-based FILE overwrites, NUL bytes are accepted but scanf whitespace stops the write, so retry ASLR layouts with whitespace in pointer bytes. In wide-FSOP, the command string bytes are also FILE flags; pick a command prefix that does not set the checked bits.
- **Artifacts:** `C:\Users\gh0st69\Documents\Codex\solved-challenges\pwn-ctf\the-emptiness-machine\exploit.py`
## scriptsorcerers_10289 - ScriptCTF-style, 2026-08-08
- **Class:** format string + magic-command file read, remote-only solve without the ELF.
- **Bug:** input is passed to `printf(user_input)`, and any input with the prefix `FSOP` later takes a branch that prints `Data: %s` from a file-backed buffer.
- **Primitive:** one-shot `%hn` write before the `FSOP` branch consumes the global filename.
- **Chain:** leak the gifted writable global -> find `flop.txt` at `gift - 0x20` -> send `FSOP%26461c%8$hn + p64((gift - 0x20) + 2)` -> overwrite `op` with `ag` -> branch opens `flag.txt` and prints the flag.
- **What was new / cost time:** plain `%n` looked dead because `n` causes the service to exit, but the key was order-of-operations: unsafe `printf` first, then the `FSOP` file-read branch, then the `n`-driven exit. That made a same-request write-then-read workable.
- **Reusable takeaway:** When a magic command uses writable global state after an unsafe `printf`, a one-shot `%hn` can still win even if the service exits immediately after seeing `n`, as long as the sensitive branch happens later in the same request.
- **Artifacts:** `C:\Users\gh0st69\Documents\Codex\solved-challenges\pwn-ctf\scriptsorcerers_10289\exploit.py`
