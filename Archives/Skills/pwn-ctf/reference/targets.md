# Write-what-where targets — where to point a controlled write

You have an arbitrary write (tcache poison, `%n`, WWW gadget). Pick a target that is **alive for this glibc** and **reachable by the program's control flow** (something the process will call/return-through soon).

Ordered rough-easiest-first; check the version gate.

---

## 1. `__free_hook` / `__malloc_hook`  (glibc ≤ 2.33)

- `__free_hook = system` (or a one_gadget). Then `free(chunk)` where the chunk's **data** starts with `"/bin/sh\0"` → `system("/bin/sh")`.
- `__malloc_hook = one_gadget`; trigger with any `malloc` (e.g. a large request that also sets up a register constraint).
- Dead after 2.34.

## 2. GOT entry  (Partial RELRO only)

- Overwrite `func@got` with `system`/one_gadget where the program next calls `func` — ideally `func` called with your buffer as arg1 (`printf(name)`→`system(name)`).
- Full RELRO → GOT is read-only; skip.

## 3. Saved return address on the stack  (any version)

- Needs a **stack leak** (`environ`). Overwrite the saved return of a frame the program will return through. Prefer a frame **off the allocation path** (main's, triggered by "quit") to avoid self-corruption (`gotchas.md`).
- The most reliable modern finisher for 2.34+ and the default under seccomp (write an ORW ROP chain).

## 4. `_IO_2_1_stdout_` / FSOP  (2.34+ when hooks gone)

- **Leak variant**: 1-byte partial overwrite of `_IO_write_base` to dump adjacent libc/heap on the next buffered stdout write.
- **Control variant (house of apple 2)**: forge `_wide_data`, set the FILE `vtable=_IO_wfile_jumps`, drive `_IO_wfile_overflow`→`_wide_vtable->__doallocate`. Triggers on `exit`/`fflush`/buffered IO. Respects `_IO_vtable_check`.
- Field offsets shift by version — keep a table.

## 5. exit handlers (`__exit_funcs`)  (2.34+)

- `__run_exit_handlers` calls pointer-**mangled** fn ptrs (`ror 0x11` then `xor fs:[0x30]`). Need the mangle key (leak `fs:[0x30]` from TLS/stack) to forge one. Then any `exit()`/return-from-main triggers it.
- Alternative: overwrite `initial` exit-func struct wholesale.

## 6. `tls_dtor_list` / `__call_tls_dtors`  (2.34+)

- Similar pointer-mangling; runs on thread/exit teardown.

## 7. `global_max_fast`  (unsorted-bin attack enabler)

- Unsorted-bin attack writes a large `main_arena` value here → makes huge sizes "fastbin", enabling fastbin poisoning into arbitrary regions. Niche now.

---

## Choosing under constraints

| Situation | Best target |
|---|---|
| glibc ≤ 2.31, heap primitive | `__free_hook = system` |
| glibc 2.34+, heap + stack leak | saved return + ORW/one_gadget |
| glibc 2.34+, no stack leak | FSOP (house of apple) or exit handlers |
| Partial RELRO, any | GOT overwrite |
| format string only | GOT (partial RELRO) or saved return |
| seccomp present | any of the above, but payload = ORW ROP, not system |

**Reachability check**: after the write, what does the program do that routes through your target? malloc/free (hooks), a specific libc call (GOT), a return (stack), exit/fflush (FSOP/exit handlers). If nothing triggers it, the write is inert — pick a target on the live path or drive the program to trigger it (menu "quit", trigger another alloc, etc.).
