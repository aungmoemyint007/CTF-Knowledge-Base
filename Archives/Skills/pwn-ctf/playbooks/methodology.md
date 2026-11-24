# Methodology — the 6-stage loop in depth

The whole point: **do not wander.** State which stage you're in, finish it, verify it in gdb, move on.

```
DEFINE → RECON → LEAK → CORRUPT → CONTROL → WIN
```

---

## DEFINE

Answer these five before touching an exploit:

1. **Arch / bits** — `file`, `checksec`. (This skill assumes Linux x86-64.)
2. **Protections** — RELRO (partial → GOT writable), canary, NX (almost always on → ROP not shellcode), PIE (need a binary leak), **seccomp** (ORW jail?).
3. **libc version** — dictates which control targets are alive (hooks? safe-linking? alignment check?). `reference/glibc-internals.md`.
4. **Win condition** — interactive shell (`system`/`execve`)? Or a flag *file* you must ORW because `execve` is blocked?
5. **Interaction model** — menu-driven? single input? What reads user data and *how* (line-based vs fixed-length)? This decides `sla` vs `sa` (see `reference/gotchas.md`).

Output: one sentence. *"2.35, Full RELRO + seccomp ORW, PIE; menu heap app; UAF → tcache poison; win = ORW flag.txt."*

---

## RECON

Goal: find **the bug** and name **the primitive** it grants.

- `scripts/recon.sh` for the mechanical facts.
- Reverse the handlers (`reference/reversing.md`). For a heap menu, recover the **object struct**: what fields, where's the data pointer, the size, the freed-flag, any magic. Note every place user length/index is checked (or isn't).
- Classic bug tells: missing null-out after free (UAF), no bounds on index (OOB), `size+N` in a length check (overflow), `printf(user)` (fmt), `read(fd,buf,huge)` into a small buffer (BOF).

Output: "bug = X at func Y → primitive = {UAF read+write | overflow | fmt write | ...}".

---

## LEAK (defeat ASLR/PIE)

You almost always need two addresses; sometimes three.

- **Heap base** — read a freed tcache chunk's `fd`. glibc ≥2.32 it's **safe-linked**: `stored = (chunk>>12) ^ next`. With an empty bin, `fd=0` so `stored = chunk>>12`; recover `heap = (leak << 12)` region. Often the app prints only 5 bytes → `(u64(x)<<8) - offset`.
- **libc base** — free enough chunks to spill one into the **unsorted bin**; its `fd`/`bk` point into `main_arena` inside libc. `libc.address = leak - KNOWN_OFF`. Find `KNOWN_OFF` once in gdb (`p &main_arena` region) or from the dump.
- **Stack** — read `environ` from libc (it holds a stack pointer). Poison an allocation onto `&environ` and `show`. Never hardcode a stack address; it moves with argv/env length.

Verify **every** leak in gdb before proceeding. A wrong offset here wastes hours downstream.

---

## CORRUPT (write where you want)

Turn the primitive into a controlled write.

- **tcache poison** (most common, ≥2.32 needs safe-linking): free two chunks of the same size; overwrite the first's `fd` with `protect(chunk_addr, target)`; two allocs later you get a chunk *at* `target`. Respect the **16-alignment** check on 2.35 — `target` must be 16-aligned.
- **overflow** → clobber next chunk's size (fake big chunk / overlap) or fd.
- **fmt `%n`** → arbitrary write, one/two bytes at a time (`format-string.md`).

Get this to a clean **write-what-where** and confirm it in gdb.

---

## CONTROL (redirect execution)

Point the write at something the CPU will jump through. Pick a target that's **alive for this glibc** (`reference/targets.md`):

- **saved return address** on the stack — universal; needs a stack leak. Prefer a frame **not on the allocation path** to avoid self-corruption (`gotchas.md`: frame collision).
- **`__free_hook` / `__malloc_hook`** — ≤2.33 only. `__free_hook = system`, then `free(chunk("/bin/sh"))`.
- **GOT entry** — partial RELRO only.
- **`_IO_2_1_stdout_` / FSOP** — 2.34+ when hooks are gone; overwrite the FILE vtable / `_IO_str_overflow` path.
- **exit handlers** — `__run_exit_handlers`, pointer-mangled; needs a PIE/libc leak and the mangle key (`fs:[0x30]`).

---

## WIN

- **Shell allowed:** `one_gadget ./libc.so.6` for a constraint-satisfying magic address, or a `system("/bin/sh")` / `execve` ROP.
- **seccomp ORW:** build `openat(AT_FDCWD,"flag.txt",0) → read(3,buf,0x100) → write(1,buf,0x100)` (`scripts/orw_rop.py`, `playbooks/seccomp-orw.md`).
- **return-to-flag:** occasionally the flag is already in memory / a `win()` exists — just return there.

---

## Verify like you mean it

- Each stage: prove it in gdb (`scripts/gdbtmux.sh`, `find_offset.py`).
- Whole exploit: run **5×** locally. Heap grooming flakiness is a bug in your groom, not bad luck — fix it (fill tcache deterministically, account for the app's own startup allocations).
- Remote: same libc/ld, re-measure or leak anything stack-relative, add small `recvuntil` syncs, raise timeouts.
