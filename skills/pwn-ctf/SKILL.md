---
name: pwn-ctf
description: Userland binary exploitation (Linux x86-64) for authorized CTF/security research, including heap, stack, format strings, seccomp ORW, and ROP. Use for any pwn challenge or supplied binary/libc/ld. Route crashes, hangs, desyncs, and flaky stages to the fast $pwn-debug pipeline, which chooses pwndbg, GEF, or batch GDB per question. Includes recon, exploit, debugging, and solve-logging workflows.
---
# pwn-ctf

Userland exploitation, loop-driven. The goal is never "run a tool" — it is **turn one memory-corruption primitive into controlled execution and win**, then leave behind a clean, re-runnable `exploit.py`.

> **Fast failure routing:** if the exploit crashes, hangs, desynchronizes, or only works intermittently, invoke `$pwn-debug`. It runs a short REPRODUCE → LOCATE → EXPLAIN → FIX → VERIFY pipeline and selects GEF or pwndbg per probe.

> Scripts live in `scripts/` and are the fast path. `recon.sh` triages a target in one shot; `template.py` is the exploit skeleton; `find_offset.py` measures runtime stack offsets headlessly; `orw_rop.py` builds seccomp ORW chains; `gdbtmux.sh` drives GDB/GEF non-interactively over tmux.

---

## 0. Before anything: scope

CTF challenge, your own target, or an authorized engagement only. If a "target" is a live third-party service with no authorization, stop and ask. Everything below assumes a challenge binary you were given.

---

## 1. Mental model — the 6 stages

Every userland pwn is the same pipeline. Name where you are out loud.

```
DEFINE  → what binary, what libc, what protections, what's the win condition (shell? flag file? ORW?)
RECON   → reverse the target; find the BUG and the PRIMITIVE it grants
LEAK    → defeat ASLR/PIE: get a heap addr, a libc addr, maybe a stack addr
CORRUPT → use the primitive to write where you want (tcache poison / overflow / fmt %n / hook)
CONTROL → redirect execution (saved return, GOT, __free_hook, IO vtable, one_gadget)
WIN     → system("/bin/sh")  OR  seccomp ORW chain  OR  return-to-flag
```

Say it as a sentence before coding: *"glibc 2.35, Full RELRO + seccomp ORW; UAF via clone gives tcache poisoning; leak heap+libc from freed chunks; poison over main's saved-return; win with openat/read/write."* That one line is the whole exploit.

### Decision tree

```
Just got the files?          → scripts/recon.sh ./chall ./libc.so.6      (file, checksec, seccomp, libc, gadgets)
Stripped / need to reverse?  → reference/reversing.md  (+ IDA MCP if connected; objdump/gdb always work)
What class is it?
  heap (malloc/free/UAF)     → playbooks/heap.md
  stack overflow / ROP       → playbooks/stack.md
  printf(user_input)         → playbooks/format-string.md
  seccomp installed          → playbooks/seccomp-orw.md   (compose with heap/stack for the write)
Need a libc/stack offset?    → scripts/find_offset.py   (headless batch-gdb)
Writing the exploit?         → cp scripts/template.py exploit.py
  Debugging a crash/hang?      → `$pwn-debug` (adaptive GEF/pwndbg pipeline; use scripts/gdbtmux.sh for batch runs)
Which glibc version?         → reference/glibc-internals.md   (mitigations per version)
```

---

## 2. Recon (always first)

```bash
scripts/recon.sh ./chall ./libc.so.6
```

Tells you in one screen: arch, RELRO/canary/NX/PIE, **seccomp filter** (is it an ORW jail?), glibc version, whether the libc **enforces the tcache alignment check**, key libc symbols, and a starter gadget set. Read `playbooks/methodology.md` for how to convert that into a plan.

If the binary is patched to a provided libc/ld, run with them:

```bash
# patch once so ./chall uses the challenge libc + loader
pwninit               # or: patchelf --set-interpreter ./ld-*.so.2 --set-rpath . ./chall
```

---

## 3. The primitives cheat-sheet (what bug → what to do)

| Bug you found | Primitive | Playbook |
|---|---|---|
| UAF read on freed chunk | leak heap (safe-linked fd) / libc (unsorted fwd ptr) | heap.md |
| UAF write / double-free | tcache poison → arbitrary alloc → arbitrary write | heap.md |
| Heap overflow | overwrite adjacent chunk size/fd → poison / consolidate | heap.md |
| Off-by-one / null byte | chunk-size corruption → overlap | heap.md |
| Stack BOF, no canary | ret2libc / ROP directly | stack.md |
| Stack BOF, canary | leak canary first (fmt / partial read) then ROP | stack.md |
| `printf(buf)` | leak (stack/libc/canary) **and** arbitrary write via `%n` | format-string.md |
| Any write-what-where | GOT (partial RELRO) / `__free_hook` / `__malloc_hook` (≤2.33) / IO vtable / saved return | reference/targets.md |

---

## 4. Control targets by glibc era (critical — pick a live one)

```
≤ 2.33   __free_hook / __malloc_hook  (easiest: free a chunk whose data = "/bin/sh")
2.34+    hooks REMOVED. Use: saved return via stack write, _IO_2_1_stdout_ / FSOP,
         exit handlers (__run_exit_handlers, tls-dtor, ptr-mangled), or apply_rtld.
2.32+    tcache/fastbin fd is SAFE-LINKED:  fd = (chunk_addr >> 12) ^ target    (protect())
2.35     tcache 16-alignment ENFORCED: allocations must be 16-aligned or "unaligned tcache
         chunk detected" abort. Target a 16-aligned slot (e.g. saved rbp), not rbp+8.
```

When hooks are gone and there's seccomp, the reliable finisher is: **tcache-poison an allocation onto a saved return address, write an ORW ROP chain, trigger the return.** See the worked example.

---

## 5. Worked example — `dead_library` (glibc 2.35, Full RELRO, seccomp ORW)

The canonical modern heap+ORW solve; the whole playbook set is drawn from it.

- **Bug:** `clone` `memcpy`s the whole 0x38 struct including the freed-flag → free the original and you keep a live dangling handle = **UAF read + write**.
- **Leaks:** UAF-read a freed 0x110 tcache chunk (safe-linked fd → heap base) and a freed 0x430 unsorted chunk (main_arena fwd ptr → libc base).
- **Stack leak:** tcache-poison the 0x110 bin to `&environ`, alloc over it, `show` → stack address.
- **Control:** poison again onto **main's saved-rbp slot** (16-aligned; measured `*environ - 0x128`), write an ORW ROP chain, then pick menu option **8 (quit)** so `main` returns into it. `main` has no canary and its frame is *above* the writer's, so nothing self-corrupts.
- **Win:** `openat(AT_FDCWD,"flag.txt",O_RDONLY) → read → write(1)`.

Three traps this example teaches (all in `reference/gotchas.md`):
1. **Fixed-length reads desync the menu** — a `read(fd,buf,24)` name field needs ≥24 bytes and a raw `send` (not `sendline`); `sla` after it silently drifts every later step.
2. **Frame collision self-kill** — allocating over `edit`'s *own* return slot makes tcache's `e->key=0` zero the *allocator's* return address → SIGSEGV on return. Target a frame that isn't on the alloc path (main's).
3. **Alignment check** — 2.35 rejects non-16-aligned tcache chunks; aim at the aligned saved-rbp and let the 8-byte prologue slide the ROP onto rbp+8.

---

## 6. Loop discipline

```
recon → hypothesize primitive → build ONE stage → verify in gdb → next stage
```

### Debugger selection

- **pwndbg:** prefer for `context`, cyclic offsets, heap/tcache views, `vis`, and `bins`.
- **GEF:** prefer for `vmmap`, `telescope`, watchpoints, heap chunks/bins, and concise batch output.
- **Plain/batch GDB:** use when plugin output is unstable or evidence must be deterministic.

`$pwn-debug` records the selected plugin and falls back immediately when a command is unavailable.

- Verify each leak/write **in gdb** before building on it (`scripts/gdbtmux.sh gdb "..."` or `find_offset.py`).
- Re-run the exploit **5×** before calling it done — heap grooming is often flaky; fix the groom, don't pray.
- Keep constants (offsets, gadget addrs) named at the top of `exploit.py`, not inline magic.
- When remote fails but local works: check libc/ld match, ASLR-independent offsets (stack deltas can shift with argv/env — re-measure or use a stack leak, never a hardcoded stack addr).

---

## 7. Bank the lesson (MANDATORY — do this the moment the flag drops)

Solving is only half the value; the other half is **growing this skill**. The instant a challenge is solved, before moving on:

1. **Append an entry to `solve-log.md`** using the template there — class/glibc, bug, primitive, chain, *what was new or cost time*, the reusable takeaway, and the exploit path.
2. **Fold each generalizable lesson into the right file**, so next time it's automatic, not re-learned:
   - a silent time-sink or footgun → add to `reference/gotchas.md`
   - a version-specific mitigation/target → `reference/glibc-internals.md` / `reference/targets.md`
   - a new technique or a cleaner recipe → the matching `playbooks/*.md`
   - a reusable code snippet → a `scripts/*` helper (with a comment on *why*)
3. **If a script had a bug or a sharp edge**, fix the script — don't just note it.

Rule of thumb: if you say "ah, *that's* the trick" or "that wasted 20 minutes", it belongs in a file. A solve that teaches nothing new still gets a one-line log entry (confirms the playbook held). Never skip this step — a lesson not written is a lesson re-paid.

### Detailed writeup (MANDATORY)

Alongside the exploit and `solve-log.md` entry, save a human-readable `writeup.md` for every solved challenge. Use the same voice and depth as a strong teammate handoff: enough detail that someone can understand the bug, replay the exploit, and reuse the lesson without reopening the whole challenge.

Minimum writeup shape:

1. `Summary` — challenge type, what the bug was, and the final win condition.
2. `Recon` — what facts or leaks established the primitive.
3. `Exploit strategy` — the shortest honest explanation of the attack chain.
4. `Key observations` — the one or two details that made the challenge look harder than it was.
5. `Exploit details` — addresses, offsets, payload structure, and why the final payload works.
6. `Final exploit` — point at the canonical `exploit.py` and describe expected output.
7. `Lessons learned` — generalizable takeaways worth reusing later.

Keep it challenge-specific, not generic textbook prose. Prefer exact evidence and concrete pivots over long background explanation.

### 8. Clean state (MANDATORY)

After logging and folding the lesson, clean transient challenge state before starting another task:

1. Preserve only the canonical exploit, solve log, required patched binary/libc/ld, and deliberate notes.
2. Remove or quarantine core dumps, GDB/GEF/pwndbg transcripts, cyclic junk, generated payloads, sockets, and temporary leaks.
3. Never preserve passwords, tokens, live shell history, or unredacted target secrets in the skill.
4. Close GDB/tmux sessions and reset the evidence ledger; keep the exploit reproducible from a clean launch.

---

## Layout

```
pwn-ctf/
├── SKILL.md                     ← you are here
├── solve-log.md                 lessons banked from every solve (UPDATE AFTER EACH WIN — §7)
├── reference/
│   ├── glibc-internals.md       tcache/fastbin/bins, safe-linking, per-version mitigations
│   ├── gadgets.md               ROP/SROP/ret2csu, syscall numbers, one_gadget, stack pivots
│   ├── targets.md               where to point a write-what-where, per glibc era
│   ├── gotchas.md               the silent killers (desync, frame collision, alignment, off-by-8)
│   ├── reversing.md             stripped-binary workflow, struct recovery, IDA-MCP + objdump/gdb
│   ├── ida-mcp.md               IDA 9.4 + ida-pro-mcp tool map, decompile-driven loop, IDAPython 9.x
│   └── debugging.md             gdb/GEF/pwndbg recipes, heap inspection, batch gdb
├── playbooks/
│   ├── methodology.md           the 6-stage loop in depth
│   ├── heap.md                  tcache poison, UAF, house-of-*, overlap, safe-linking math
│   ├── stack.md                 BOF, ret2libc, ROP, SROP, ret2csu, pivots, canary handling
│   ├── format-string.md         %n write engine, leak indexing, short-write trick
│   └── seccomp-orw.md           dump filter, build openat/read/write, mmap/sendfile variants
└── scripts/
    ├── recon.sh                 one-shot triage
    ├── template.py              exploit skeleton (LOCAL/GDB/REMOTE)
    ├── find_offset.py           headless batch-gdb offset measurement
    ├── orw_rop.py               ORW chain builder (import into exploit)
    ├── gdbtmux.sh               non-interactive GDB/GEF over tmux
    └── debug.py                 bounded crash/hang triage + concise debugger snapshot
```

Authorized targets only. Prove one primitive, escalate to control, capture the flag, leave a clean script.
