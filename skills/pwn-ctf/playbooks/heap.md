# Heap playbook (glibc / ptmalloc, x86-64)

Modern heap pwn is mostly **tcache**. Master tcache poisoning + safe-linking and most CTF heaps fall.

---

## Chunk & bin refresher

- Allocation granularity 0x10; min chunk 0x20. Requested `n` → chunk `align_up(n+8, 0x10)`, min 0x20. `malloc(0x18..0x28)`→0x30 chunk, etc.
- **tcache**: 64 bins, sizes 0x20…0x410, **7 chunks** each (default). LIFO singly-linked via `fd` at chunk data[0]. Per-thread, checked first. `e->key` (data[1]) points at the tcache_perthread_struct — used for the double-free check.
- **fastbins**: sizes 0x20…0x80, LIFO singly-linked, only used after tcache bin is full.
- **unsorted / small / large**: a freed chunk not fitting tcache/fastbin goes to unsorted; its `fd`/`bk` point into `main_arena` → **libc leak**. Sizes ≥0x420 (i.e. > tcache max) go straight there.

---

## Leaks

### Heap base (safe-linked fd, ≥2.32)
Free a chunk into an otherwise-empty tcache bin. Stored fd = `(chunk_addr >> 12) ^ 0` = `chunk_addr >> 12`. UAF-read it:
```python
leak = u64(read_freed_fd())          # = heap>>12 ish
heap = leak << 12                     # page-align the region
# many apps print only 5 bytes: heap_base = (u64(x.ljust(8,b'\0')) << 8) - KNOWN
```

### libc base (unsorted bin)
Free a chunk **too big for tcache** (or fill the tcache bin then free one more) so it lands in unsorted. Its `fd` = `main_arena + 96` (varies). UAF-read → `libc.address = leak - OFF`. Get `OFF` once in gdb:
```
gef> x/gx <freed_chunk>        # value is main_arena+X inside libc
gef> p/x <that> - <libc_base>  # OFF
```

### Stack (via environ)
`environ` in libc holds a live stack pointer. Poison an alloc onto `&environ`, `show` it → stack leak. Then compute the saved-return you want with `scripts/find_offset.py`.

---

## Safe-linking (glibc ≥ 2.32)

Every tcache/fastbin `fd` is stored **mangled**:
```
stored_fd = (chunk_addr >> 12) ^ next_ptr           # where chunk lives at chunk_addr
```
So to make the next allocation come from `target`, write into the freed chunk at `pos`:
```python
def protect(pos, ptr):  return ptr ^ (pos >> 12)     # pos = addr of the chunk you're editing
def reveal(pos, val):   return val ^ (pos >> 12)
edit(freed, p64(protect(freed_addr, target)))
```
`target` (and thus `freed_addr`) matters: **`protect` uses the address of the chunk that holds the fd**, not the target.

---

## tcache poisoning — the workhorse

```
A = alloc(sz); B = alloc(sz)
free(B); free(A)                      # bin: A -> B   (A is head)
edit(A, p64(protect(A_addr, TARGET))) # A.fd -> TARGET
alloc(sz)                             # returns A
alloc(sz)                             # returns a chunk AT TARGET  <-- arbitrary write
```

Requirements / gotchas:
- **Count**: tcache_get needs `count > 0`. If you poisoned by hand you may have desynced the count vs the chain — re-`free` a known chunk to rebuild `count` before the two allocs (this was the "poison B" fix in dead_library).
- **Alignment (2.35+)**: `TARGET` must be **16-aligned** or `malloc(): unaligned tcache chunk detected`. Aim at a 16-aligned slot (saved rbp) and let an 8-byte prologue push the ROP to +8.
- **Frame collision**: if `TARGET` is the saved-return of a function *on the allocation path*, the `e->key` write (which zeroes/writes chunk data[1] on alloc) or the write itself can corrupt the allocator's own frame → SIGSEGV on return. Target a frame that is NOT active during the alloc (e.g. `main`'s saved return, triggered by a later "quit").
- **Double-free detection**: tcache checks `e->key == tcache`. To double-free, corrupt `key` first (edit data[1]) or use fastbin (needs different-index interleave).

---

## Other techniques (reach for when tcache alone won't do)

| Technique | When | Idea |
|---|---|---|
| **tcache dup / count corruption** | need N chunks at target | overwrite tcache `counts[]` in the perthread struct |
| **House of Botcake** | 2.29+, need overlap w/o obvious UAF | consolidate then reclaim an unsorted chunk overlapping a tcache one |
| **House of Spirit** | control a fake chunk in bss/stack | free a crafted chunk so malloc returns your fake region |
| **House of Force** | old glibc (<2.29), top-chunk overwrite | corrupt top size to `-1`, malloc huge to reach target |
| **Unsorted-bin attack** | write a large value (main_arena) to a target | classic, mostly for `global_max_fast` / IO; rarer now |
| **Large-bin attack** | write a heap/libc ptr to target | corrupt `bk_nextsize`; 2.30+ has checks |
| **Overlapping chunks** | off-by-one / size confusion | make two allocations alias, edit one to poison the other's metadata |
| **tcache stashing unlink** | 2.29+ | calloc path stashes smallbin→tcache; write a controlled ptr |

---

## Control finishers (post write-what-where)

- **≤2.33**: `__free_hook = system` (or one_gadget), then `free(chunk_with_"/bin/sh")`. Simplest possible.
- **2.34+**: hooks gone. Use **saved return + ROP** (needs stack leak), **FSOP** on `_IO_2_1_stdout_`/`stderr` (`reference/targets.md`), or **exit-handler** overwrite.
- **seccomp**: whatever the finisher, the payload is an **ORW ROP chain** (`playbooks/seccomp-orw.md`).

---

## Debug checklist when a poison "doesn't work"

1. `gef> heap bins` / `heap bins tcache` — is your chunk actually in the bin, count right?
2. Is the fd **mangled correctly**? Recompute `protect(chunk_addr, target)` with the *chunk's* address.
3. Alignment: is `target` 16-aligned (2.35)?
4. Did an earlier arbitrary-alloc pollute the bin head/count? Rebuild before relying on it.
5. Did the app itself malloc/free during your sequence (menu prints, strdup)? Account for it.
6. Frame collision? If it crashes *on return from the allocating function*, you overwrote its own frame — pick another target.
