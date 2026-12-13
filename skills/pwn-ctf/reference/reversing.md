# Reversing a challenge binary

Goal: recover the **bug**, the **object struct**, and the **interaction protocol** (how each field is read). You don't need a full decompile — you need those three things.

---

## Tools, in order of leverage

1. **IDA MCP** (if connected): decompile functions, rename, view xrefs directly. Ask for `main`, each menu handler, and the struct at the global array. If the MCP tools aren't exposed in the session, say so and fall back — objdump/gdb give the same answers. **Full tool map + IDA 9.4 workflow → [ida-mcp.md](ida-mcp.md).** Start with `survey_binary`, decompile > disasm, rename/retype every pass.
2. **objdump** (always works): `objdump -d -M intel ./chall > dl.asm`. Read `main` + handlers.
3. **gdb/GEF** for dynamic truth: break in a handler, inspect the struct live.
4. Ghidra/Binja/radare if you want a decompiler locally.

---

## Fast static pass (objdump)

```bash
objdump -d -M intel ./chall > /tmp/dl.asm
# handlers are usually reached via a jump table after reading the menu choice:
grep -n "notrack jmp\|jmp .*rax" /tmp/dl.asm         # indirect dispatch
# decode the jump table (offsets are int32 rel to the table base):
python3 -c "
import struct;d=open('./chall','rb').read();base=0xTABLE
for i in range(N):
    o=struct.unpack('<i',d[base+i*4:base+i*4+4])[0];print(i,hex(base+o))"
```

Find the global object array: handlers index `lea rax,[rip+X] # ADDR` then `[ADDR + idx*8]`. That `ADDR` is your book/note array; the element size (often `malloc(0x38)`) and field offsets come from the `mov [rax+0xNN], ...` stores in the "add" handler.

**Recover the struct** by cataloguing the offsets used:
```
+0x00 .. +0x17  inline name/title (fixed read)
+0x18           content pointer   (mov [rax+0x18], <malloc ret>)
+0x20           size
+0x28           length
+0x30           freed flag        (checked as `if [rax+0x30] != 0` before use)
+0x34           magic (0xdeadb00c) — integrity/canary-ish
```

---

## Identify the read primitive per field (decides sla vs sa)

This is the step people skip and then desync (`gotchas.md #1`). For each field, find **how** it's read:

- `call read@plt` with a fixed size in `edx` → exact-length raw read → send raw, ≥ that many bytes (`sa`).
- A helper that loops `read(0,&c,1)` until `\n` → line read → `sla` is fine.
- `scanf("%lu")`/`strtoul` of a line → numeric line → `sla` with the decimal.

Note it next to each menu wrapper in your exploit.

---

## Spot the bug (common tells)

- **UAF**: `free()` but the array slot / pointer is **not zeroed** afterward; or a `clone`/`copy` that duplicates a pointer (and the freed-flag) → dangling handle.
- **OOB index**: index checked `> MAX` but stored **signed** (negatives slip), or not checked at all.
- **Overflow**: length check like `if (len > size + 8)` (deliberate slack), or `read(0,buf,user_len)` with `user_len` unbounded.
- **Double free**: free path doesn't set the freed-flag, or checks it after the free.
- **Type/size confusion**: `edit` uses a length independent of the original `size`.
- **Off-by-null**: `buf[len]=0` where `len==size`.

---

## Confirm dynamically

```bash
scripts/gdbtmux.sh start ./chall
scripts/gdbtmux.sh gdb "b *$(handler_addr)"
scripts/gdbtmux.sh run
scripts/gdbtmux.sh gdb "x/8gx <struct_addr>"     # verify fields
scripts/gdbtmux.sh gdb "heap chunks"             # GEF: see the layout
```

---

## seccomp

If `seccomp_init`/`seccomp_rule_add`/`seccomp_load` appear in the PLT, it's an ORW-style jail — dump it (`seccomp-tools dump`) and go to `playbooks/seccomp-orw.md`. The recon script does this for you.
