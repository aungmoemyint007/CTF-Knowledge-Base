# Format-string playbook

`printf(user_controlled)` gives you both a **leak engine** (`%p`/`%s`) and an **arbitrary write** (`%n`). One bug, full compromise.

---

## 1. Find your offset on the stack

```python
p.sendline(b"AAAAAAAA" + b".%p" * 12)
# find where 0x4141414141414141 appears -> that %N$ is your controlled slot
```
Or directly: `%N$p` for increasing N until you see `0x4141...`. That N is the index of your buffer on the stack.

---

## 2. Leak

- **libc**: `%N$p` where slot N holds a `__libc_start_main+X` / return addr → `libc.address = leak - X`. Walk slots (`%1$p.%2$p...`) to spot libc/stack/PIE pointers.
- **canary**: the slot that looks like `0x...00` (ends in a null byte, high entropy).
- **PIE**: a slot holding a `0x55...`/`0x56...` code pointer → `elf.address = leak - off`.
- **arbitrary read**: put `target` addr in your buffer, then `%M$s` where M points at it → prints memory at `target`.

---

## 3. Write with `%n`

`%n` writes the **number of chars printed so far** to the pointer in the arg slot. `%hn`=2 bytes, `%hhn`=1 byte, `%n`=4 bytes.

**Strategy: write 2 bytes at a time (`%hn`)** — printing 4 billion chars for a full 8-byte `%n` is infeasible.

pwntools does the arithmetic for you:
```python
from pwn import fmtstr_payload
payload = fmtstr_payload(offset, {target_addr: value}, write_size='short')
p.sendline(payload)
```
- `offset` = the N from step 1.
- It emits `%…c%hn` sequences and lays the target addresses at the right stack slots.
- `write_size='short'` = `%hn` (2-byte) chunks — the usual choice.

### Manual (when the buffer position is awkward / limited length)
Order the writes **ascending by the value to print** (each `%n` counts cumulatively). Place the 3–4 target address words after the format directives, referenced by absolute `%k$hn` so the addresses don't need to interleave with padding.

---

## 4. What to overwrite

Same target menu as everything else (`reference/targets.md`), chosen by glibc era:

- **GOT entry** (partial RELRO): overwrite `printf@got`/`exit@got` → `system` or a one_gadget. If you can make the program call the overwritten func with a controlled arg (e.g. `printf(name)` → `system(name)`), even better.
- **`__free_hook`/`__malloc_hook`** (≤2.33).
- **saved return address** (need a stack leak) → one gadget or a staged ROP.
- **exit handlers / `_IO_2_1_stdout_`** (2.34+).

**One-shot trick**: overwrite a GOT slot for a function that's about to be called with your buffer as arg 1 → `system("/bin/sh")` with a single well-placed write.

---

## 5. Repeated vs one-shot printf

- **Loop** (printf called each round): leak in round 1, write in round 2+, comfortable.
- **Single printf**: everything in one payload — leak isn't possible in the same shot, so target something ASLR-independent (GOT via PIE-relative if no PIE, or use a two-stage where the first write redirects control back into the vuln for a second shot).

---

## Checklist

- [ ] buffer offset N found (`%N$p` shows your marker)
- [ ] needed leaks captured (libc/canary/PIE)
- [ ] `fmtstr_payload(offset, {addr: val}, write_size='short')`
- [ ] target alive for this glibc
- [ ] if length-capped: split writes, use `%k$hhn` byte writes, ascending order
