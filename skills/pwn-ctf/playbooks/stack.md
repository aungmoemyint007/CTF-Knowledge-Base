# Stack playbook — BOF, ret2libc, ROP, SROP, pivots

NX is on ~always → you don't inject shellcode, you **chain existing code** (ROP). PIE/canary decide how much you must leak first.

---

## 1. Find the offset to the saved return

```python
from pwn import cyclic, cyclic_find
p.sendline(cyclic(200))
# crash in gdb: read $rsp (or the faulting value)
off = cyclic_find(0x6161616c)          # 4 bytes from the crash
```
Or headless: `scripts/find_offset.py` against a breakpoint on the vulnerable `ret`.

Layout to the return: `[buf][saved rbp (8)][saved rip]`. `offset = distance(buf, saved_rip)`.

---

## 2. Canary (if present)

- **Leak it**: format string (`%p` walk), or an overflow that `puts`/`printf`s past the string into the canary (byte before canary is `\x00`; send exactly enough to print it).
- **Byte-by-byte brute** (forking server only — canary is constant across forks): guess each of the 8 bytes, keep the one that doesn't crash. 256×8 ≈ 2048 requests.
- Put the leaked canary back at its slot in your payload: `[buf][canary][saved rbp][rop]`.

---

## 3. PIE / libc leak

- **PIE**: leak any binary address (GOT entry via a printf `%s`, a saved rip on the stack) → `elf.address = leak - known_off`.
- **libc**: `puts(puts@got)` then `libc.address = leak - libc.sym.puts`. Classic ret2plt-leak:
```python
rop = ROP(elf)
rop.raw(pop_rdi); rop.raw(elf.got.puts); rop.raw(elf.plt.puts); rop.raw(elf.sym.main)
# recv leak, set libc.address, second stage = ret2libc / ORW
```

---

## 4. Build the chain

Prefer pwntools `ROP`:
```python
rop = ROP(libc)
rop.call("execve", [next(libc.search(b"/bin/sh")), 0, 0])   # or system("/bin/sh")
payload = flat({offset: rop.chain()})
```
Stack alignment: `system`/`do_system` need `rsp` 16-aligned at the `call` → add one bare `ret` gadget before the call if you get a `movaps` SIGSEGV.

### Manual gadgets
```
pop rdi ; ret        arg0
pop rsi ; ret        arg1
pop rdx ; pop rbx ; ret   arg2 (modern libc often only has the pop-rbx variant)
pop rax ; ret        syscall number
syscall ; ret        (byte-scan 0f 05 c3 if ROPgadget misses it)
ret                  alignment pad
```

---

## 5. Special chains

- **ret2csu**: no `pop rdx`? Use `__libc_csu_init`'s two gadgets to set rdx/rsi/rdi and call a GOT entry. (Gone in some fully-static/-modern builds — check.)
- **SROP**: you control lots of stack but few gadgets. `pop rax; ret` = 15 (sigreturn) + `syscall` → CPU restores ALL registers from a `sigreturn` frame you lay on the stack (`pwn.SigreturnFrame`). Great for `execve` with a single syscall.
- **Stack pivot**: overflow is tiny (only enough for 1–2 gadgets). `leave; ret` (rsp←rbp) or `pop rsp; ret` to move onto a larger buffer you control (heap/bss) holding the real chain. Set the fake rbp accordingly.
- **ret2dlresolve**: no libc leak available (No-PIE + Partial-RELRO, and often the *only* imported func is `read` — nothing to leak with). Forge `Elf64_Rela`/`Elf64_Sym` + string to make `_dl_runtime_resolve` call `system`. pwntools `Ret2dlresolvePayload`. Recipe when hand-rolling (pwntools' auto `rop.read()` often can't set rdx and bails with `Could not satisfy setRegisters`):
  1. Stage-1 `read(0, DATA, n)` writes `dl.payload` into a fixed bss addr (pass `data_addr=DATA`).
  2. Stage-2: **`pop rdi = DATA + dl.payload.find(b"/bin/sh")`**, then jump to **PLT0** (`read@plt - 0x10`) with `dl.reloc_index` on the stack. The resolver calls `system` with *current* registers — you MUST set `rdi` yourself (unlike `rop.ret2dlresolve()`, which does it).
  3. **rdx is usually free**: if the vuln is itself a `read()`, `rdx` still holds the read count on return (glibc's `read` wrapper preserves it, `leave` doesn't touch it) — reuse it and skip the entire ret2csu/rdx setup. This alone can bring an over-budget chain back under the limit.
  4. Stage-1 `read` blocks for its full count; if that count (e.g. reused rdx=200) exceeds `len(dl.payload)`, `ljust` the send to that many bytes or it will swallow your interactive shell input → EOF.

---

## 6. seccomp'd

If `execve` is blocked, the chain becomes **ORW** (`playbooks/seccomp-orw.md`, `scripts/orw_rop.py`). You still get there via the same offset/leak work above; only the payload's tail changes.

---

## Quick checklist

- [ ] offset to saved rip confirmed (cyclic)
- [ ] canary leaked & replaced (if any)
- [ ] PIE/libc base leaked (if any)
- [ ] 16-byte alignment pad before `system`/`do_system`
- [ ] correct `pop rdx` variant
- [ ] chain verified in gdb (`b *vuln_ret`, step into the pops)
