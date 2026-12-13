# Gotchas — the silent killers

These cost hours because they **don't error loudly** — the exploit just drifts or dies one step later than the real cause. Every one here is from a real solve.

---

## 1. Fixed-length read vs line read → menu desync

The #1 time-waster. A field read with `read(fd, buf, N)` consumes **exactly N bytes, no newline handling**. If you send it with `sendline` (adds `\n`) or send fewer than N bytes, the leftover/newline bleeds into the *next* prompt and every subsequent step silently reads the wrong thing.

**Tells:** early steps work, then leaks look wrong / process exits "cleanly" at a `quit` you didn't mean to trigger / an `add` seems to skip a field.

**Rule:**
- Line-based read (`scanf("%d")`, `fgets`, `atoi` of a line) → `sendlineafter` (sla).
- Fixed-length `read(fd,buf,N)` → `sendafter` (sa) / raw `send`, and send **≥ N** bytes.
- A 24-byte title read needs 24+ bytes and no trailing newline. In dead_library, using `sla` for the `edit` content (an exact-length read) put the flag pointer 8 bytes off and printed garbage; switching that one call to `sa` fixed it.

When in doubt, reverse the reader: is it `read(0, buf, n)` (raw) or a libc line function?

---

## 2. Frame collision → self-kill on return

Allocating a tcache chunk **onto the saved-return/rbp slot of a function that is currently on the call stack during the allocation** corrupts that function's own frame. On alloc, tcache writes `e->key` (and your later write lands there too); when the allocator returns, `rip`/`rbp` is garbage → SIGSEGV **on return from the allocating function**, not where you expect.

**Tell:** crash happens right as `add`/`edit`/`alloc` returns, with a plausible-looking heap state.

**Fix:** target a saved return that is **not on the allocation path** — e.g. `main`'s saved return, then trigger it later via a "quit" menu option that makes `main` return. `main`'s frame sits above every handler, so writing it never disturbs the writer/allocator. (Exactly the dead_library fix: `edit`-frame target crashed; `main`-frame target + `8`=quit worked.)

---

## 3. tcache 16-alignment check (glibc ≥ 2.35)

`malloc(): unaligned tcache chunk detected` if the chunk you're about to hand out isn't 16-aligned. So a poisoned `target` must be **16-aligned**.

**Fix:** aim at a 16-aligned slot (a function's saved **rbp**, which is 16-aligned) and prepend **8 bytes of junk** so the ROP payload lands on `rbp+8` (the saved return). Layout: `[fake rbp (8)][rop...]`.

---

## 4. tcache count desync after a hand-poison

After you poison a bin and pull an allocation from an arbitrary address, the tcache **count** for that bin and its head may no longer reflect reality. A *second* poison that assumes `count>0`/a clean head silently returns the wrong chunk.

**Fix:** before the second poison, deterministically rebuild the bin — `free` a known chunk (or two) so `count` and `head` are what you think. (dead_library "poison B" freed a fresh chunk + the original to reset count to 2 before re-poisoning.)

---

## 5. Off-by-8 in "address of appended data"

When your ROP chain and a trailing string live in the same buffer, the string's address is `chain_start + len(chain)`, and **`chain_start` is where the CPU starts popping** — usually `saved_return`, i.e. `rbp+8`, **not** `rbp`. Mixing up which anchor you measured from puts the `"flag.txt"` pointer 8 bytes off → `openat` opens garbage, silent empty read.

**Fix:** compute string addr from the *return slot*, not the fake-rbp slot. `scripts/orw_rop.py`'s `orw_chain_at(chain_addr=rop_ret, ...)` does this for you.

---

## 6. Hardcoded stack addresses

A stack address leaked in one run is **not** valid next run (ASLR) and even the *offset* from `environ` to a frame can shift if `argv`/`envp` length differs between local and remote. Never hardcode a stack address; always leak `environ` at runtime and compute deltas. Deltas between two frames are stable; deltas to `environ` are stable **for a fixed argv/env** — re-measure for remote if the launcher differs.

---

## 7. glibc version mismatch (local vs remote)

Local uses your system libc unless you patched the binary. Always run against the **provided** libc/ld (`pwninit` or `patchelf --set-interpreter ./ld... --set-rpath . ./chall`). One_gadget constraints, offsets, and even which mitigations exist all depend on the exact libc.

---

## 8. `movaps` SIGSEGV in `system`/`do_system`

`system` executes SSE instructions that fault if `rsp` isn't 16-aligned at the `call`. If your ret2libc dies inside `do_system`, insert one bare `ret` gadget before the `system` call to realign.

---

## 9. `scanf`/`atoi` and negative or huge indices

Menu index handlers often `atoi`/`strtoul` without full bounds checks. Negative indices (`-1`) or values past the array can be an OOB read/write primitive by themselves — check the bound (`if (i > MAX)` misses negatives when stored signed).

---

## 10. Local file named like a stdlib module

Don't name a scratch script `inspect.py`, `code.py`, `token.py`, etc. in your CWD — Python imports it instead of the stdlib module and pwntools/gdb break with a confusing traceback. (Cost real time once: `/tmp/inspect.py` shadowed `inspect` and killed a gdb-python run.)

---

## 11. `pkill -f <binary_substring>`

`pkill -f dead_library` can match — and kill — your own shell/agent process running a command that contains that string. Kill by exact pid, or `pgrep` first and check.

---

## 12. Reused `rdx` on a `read()`-based BOF (and the blocking-read stdin steal)

When the vulnerable function is itself `read(0, buf, N)`, the count register **`rdx` is still `N`** at the saved-return (the glibc `read` wrapper preserves the syscall's 3rd-arg reg; `leave; ret` never touches it). So a stage-1 `read` in your ROP needs **no rdx setup** — skip ret2csu entirely. This routinely saves the 8–16 bytes that push a ret2csu chain over a tight `read` budget (a full csu-read is ~64B; the direct `pop rdi / pop rsi;pop r15 / read@plt` is ~48B).

Companion footgun: that stage-1 `read` then **blocks for the full `rdx` count**. If `rdx` (e.g. reused 200) is larger than the data you actually need to send (a `Ret2dlresolvePayload` is ~96B), the read keeps consuming — and eats the `cat flag.txt` you typed for the shell → silent EOF, no output. Fix: `send(payload.ljust(rdx_count, b"\x00"))`.
---

## 13. `%n` that "kills the service" may still be enough

If a service exits whenever input contains `n`, don't assume `%n` is unusable. First map the order of operations. If it does:

1. `printf(user_input)`
2. a sensitive branch or file read keyed by a magic prefix
3. `if ('n' in input) exit`

then a one-shot `%hn` can still win. The write only needs to survive until the later branch in the same request. This is especially useful when the branch consumes writable global state such as a filename, mode string, or pointer table.
