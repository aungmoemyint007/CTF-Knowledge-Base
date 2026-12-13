# Debugging recipes (gdb / GEF / pwndbg)

Two modes: **interactive** (via `scripts/gdbtmux.sh`, a human or the agent drives GEF over tmux) and **headless batch** (no terminal — script gdb with `-batch -x`, the `find_offset.py` technique). Use batch in sandboxes/CI where `gdb.debug()` can't spawn a terminal.

---

## Interactive over tmux (agent-drivable)

```bash
scripts/gdbtmux.sh start ./chall            # pane .0 = gdb+GEF, pane .1 = io shell
scripts/gdbtmux.sh gdb "b *\$rebase(0x1a3c)"
scripts/gdbtmux.sh gdb "run"
scripts/gdbtmux.sh gdb "heap bins"          # each call sends keys + captures output
scripts/gdbtmux.sh io  "python3 exploit.py" # run the exploit in the io pane
scripts/gdbtmux.sh attach <pid>             # attach to a paused exploit
scripts/gdbtmux.sh stop
```
`$rebase(x)` (GEF) = PIE base + x. pwndbg has similar; or `break *0x555555554000+x` after checking the map.

---

## Headless batch (no terminal)

When `gdb.debug()` / tmux aren't available (sandbox, remote CI). Drive with a python file and scripted stdin:

```bash
printf '1\n0\n256\n%s0\n8\n' "$(python3 -c 'print("T"*24,end="")')" > drive.txt
gdb -q -nx -batch -x measure.py ./chall < drive.txt
```
`measure.py`:
```python
import gdb
gdb.execute("set pagination off")
gdb.execute("break *$rebase(0x1c44)")   # or a symbol
gdb.execute("run")
maps = gdb.execute("info proc mappings", to_string=True)
libc = [int(l.split()[0],16) for l in maps.splitlines() if 'libc' in l and '.so' in l][0]
env  = int(gdb.parse_and_eval("*(unsigned long*)0x%x" % (libc+0x222200)))&(2**64-1)
rbp  = int(gdb.parse_and_eval("$rbp"))&(2**64-1)
gdb.write("libc=0x%x env=0x%x rbp=0x%x env-rbp=0x%x\n"%(libc,env,rbp,env-rbp))
gdb.execute("quit")
```
`scripts/find_offset.py` wraps exactly this. Pitfalls:
- `gdb.debug()` needs a real terminal → fails in sandboxes; use batch + stdin instead.
- Don't name your script after a stdlib module (`inspect.py` etc.) — it shadows imports.
- To attach to a live paused exploit, write `pid` to a file from pwntools, then `gdb -p $pid -batch -x insp.py`.

---

## Attach a running pwntools exploit

```python
# in exploit.py, pause before the interesting step:
import os; open("/tmp/pid","w").write(str(p.pid)); input("attach then enter")
# or gate on a file so a batch gdb can attach:
while not os.path.exists("/tmp/go"): time.sleep(0.2)
```
```bash
gdb -q -nx -batch -p "$(cat /tmp/pid)" -x insp.py
```

---

## Heap inspection (GEF / pwndbg)

```
heap chunks                 all chunks with sizes/flags
heap bins                   fastbins + tcache + unsorted/small/large
heap bins tcache            just tcache, with counts
tcachebins                  (pwndbg)
p main_arena                arena struct (fastbins, top, bins)
x/gx &__free_hook           hook state
vmmap / info proc mappings  segment bases (libc/heap/stack)
telescope <addr>            (pwndbg) chase pointers
```

Verify a **tcache poison** landed:
```
heap bins tcache            # your bin: count and the chain head
x/gx <freed_chunk>          # the raw (mangled) fd
p/x <fd> ^ (<chunk>>>12)    # demangle -> should equal your target
```

---

## Useful breakpoints

```
b *$rebase(<vuln_ret>)       just before a return you hijack
b malloc / b free            catch allocator calls (log rdi)
b __libc_message             glibc abort messages (unlink/tcache/… corruption)
catch syscall openat read write   ORW debugging under seccomp
```
`__libc_message` breaking means glibc detected corruption — the message (`unaligned tcache`, `invalid pointer`, `double free`) tells you exactly which check you tripped (`gotchas.md`, `glibc-internals.md`).

---

## Symbol-less binaries

Break by rebased offset: `b *$rebase(0xNNN)`. Get the binary base from `vmmap`/`info proc mappings`. For libc symbols in a stripped-but-known libc, load it: `add-symbol-file` or just compute `libc.address + off` from the provided `libc.so.6`.
