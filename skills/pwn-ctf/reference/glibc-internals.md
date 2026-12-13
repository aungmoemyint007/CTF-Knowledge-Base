# glibc internals & per-version mitigations

Pick control targets by the **exact** libc version. `strings libc.so.6 | grep -m1 "GLIBC 2"`.

---

## Allocator quick map (ptmalloc2)

- **tcache** (2.26+): 64 bins × sizes 0x20–0x410, 7 entries each, LIFO, singly-linked `fd` at data[0]. Checked first on malloc, filled first on free. `tcache_perthread_struct` lives at the **start of the heap** — `counts[64]` (2 bytes each in newer, or 1 byte) then `entries[64]`.
- **fastbins**: 0x20–0x80, LIFO, used only when tcache bin full. Single-linked, `main_arena.fastbinsY`.
- **unsorted bin**: transit bin; freed chunk not fitting tcache/fastbin lands here; `fd`/`bk` → `main_arena` (**libc leak**). Sizes > 0x410 skip tcache entirely.
- **small/large bins**: sorted; large has `fd_nextsize`/`bk_nextsize`.
- **top chunk**: the wilderness; `size` corruption = House of Force (old).

Chunk header: `[prev_size][size|flags]` then data. Flags in low 3 bits of size: `PREV_INUSE(1) IS_MMAPPED(2) NON_MAIN_ARENA(4)`.

---

## Safe-linking (glibc ≥ 2.32)

tcache/fastbin `fd` stored as `(chunk_addr >> 12) ^ next`. Un-mangle: `next = stored ^ (chunk_addr>>12)`. For a poison, write `protect(chunk_addr, target) = target ^ (chunk_addr>>12)`.
- With an empty bin (`next=0`), a leaked `fd` = `chunk_addr>>12` → recover heap base.
- The mask uses the **holder chunk's** address, not the target's.

---

## Alignment check (glibc ≥ 2.35, backported to some 2.34)

`tcache_get`/`_int_malloc` assert the returned chunk is 16-aligned → `malloc(): unaligned tcache chunk detected`. Poison targets must be 16-aligned. Aim at saved-rbp (aligned) + 8-byte pad.

---

## Hooks — the big deprecation

| Version | `__malloc_hook`/`__free_hook`/`__realloc_hook` |
|---|---|
| ≤ 2.33 | **present & writable** — easiest finisher: `__free_hook=system; free("/bin/sh")` |
| 2.34+  | **removed entirely** — must use FSOP / saved return / exit handlers |

Also 2.34 removed `__after_morecore_hook`, changed `__libc_csu_init` (ret2csu may be gone).

---

## Targets that survive 2.34+

- **Saved return address** (needs stack leak) — universal, see `stack.md`/`gotchas.md`.
- **`_IO_2_1_stdout_` / FSOP** — overwrite the FILE struct + vtable pointer. 2.24+ added vtable validation (`_IO_vtable_check`): the vtable ptr must point inside `__libc_IO_vtables`. Use `_IO_str_jumps`/`_IO_wstr` legal vtables, or the **house of apple / house of emma / house of cat** techniques (`_wide_data`, `_IO_wfile_jumps`, `vtable=_IO_wfile_jumps`, control `__doallocate`/`_codecvt`).
- **exit handlers**: `__run_exit_handlers` walks `__exit_funcs`; function pointers are **PTR_MANGLE**'d (`ror` by 0x11 then `xor fs:[0x30]`). Overwrite needs the mangle key (leak `fs:[0x30]` via stack/tls) — or overwrite the whole `initial` struct with `_dl_fini` semantics.
- **`_rtld_global._dl_load_lock` / `_dl_fini`** — advanced, rare.
- **`tls_dtor_list` / `__call_tls_dtors`** — pointer-mangled, similar to exit handlers.

---

## FSOP finisher (stdout leak & control) — sketch

Overwrite `_IO_2_1_stdout_`:
- **Leak**: set `_flags`/`_IO_write_base` low bytes so the next buffered write dumps libc/heap (`_IO_2_1_stdout_` classic partial overwrite → 1-byte to `write_base`).
- **Control (house of apple 2)**: craft `_wide_data`, set `vtable = _IO_wfile_jumps`, drive `_IO_wfile_overflow` → `_wide_data->_wide_vtable->__doallocate` = your target. Trigger on `exit`/`fflush`/next buffered IO.

Keep a per-version offset table in your notes; FSOP field offsets shift between versions.

---

## Useful constants

```
AT_FDCWD          0xffffffffffffff9c
O_RDONLY/WR/RDWR  0 / 1 / 2
PROT_READ/WRITE/EXEC 1 / 2 / 4
MAP_PRIVATE|ANON  0x22
PTR_MANGLE        rol/xor with fs:[0x30]  (exit handlers, tls dtors)
tcache key check  e->key == tcache_perthread_struct  (double-free guard)
```

## Syscall numbers (x86-64, common ORW set)

```
read 0  write 1  open 2  close 3  lseek 8  mmap 9  mprotect 10
pread64 17  sendfile 40  exit 60  openat 257  getdents64 217  exit_group 231
```

---

## Version fingerprint → strategy

```
2.23    hooks, no tcache, no safe-linking      → __malloc_hook + one_gadget, unsorted attack
2.27    tcache introduced, hooks present       → tcache poison → __free_hook=system
2.29    tcache double-free key check added      → corrupt key / botcake
2.31    common CTF baseline; hooks present      → tcache poison → __free_hook
2.32    safe-linking added                      → protect() your fd writes
2.34    HOOKS REMOVED                           → FSOP / saved-return ROP / exit handlers
2.35    alignment check enforced                → 16-align poison targets  (dead_library era)
2.36+   more IO/exit hardening                  → house of apple/cat, saved-return
```
