# Triage — the first 60 seconds

Goal: answer three questions before you open a disassembler.
1. **What is it?** (format, arch, PIE, stripped, static/dynamic, language/runtime)
2. **Can I run it here?** (host arch/OS vs binary arch/OS → run vs emulate)
3. **Where does the flag live?** (STORED / CHECKED / COMPUTED — see SKILL §1)

Run `scripts/triage.sh ./chall` for all of this in one shot. What follows is how to read it and what to do manually.

---

## `file` — read every field

```bash
file ./chall
# ELF 64-bit LSB pie executable, x86-64, ... dynamically linked, ... stripped
# Mach-O 64-bit arm64 executable, flags:<... PIE>
# PE32+ executable (console) x86-64, for MS Windows
```

| Field | Why it matters |
|---|---|
| `ELF` / `Mach-O` / `PE32` | picks your disassembler (objdump / radare2 / ...) — **objdump can't read Mach-O** |
| `x86-64` / `arm64` / `aarch64` | if ≠ your host → **you can't run it natively → emulate** |
| `pie` / `pie executable` | addresses are relative; runtime base is slid (matters for scripting addresses) |
| `dynamically linked` | it calls libc; emulation must hook the imports |
| `statically linked` | self-contained; emulation is harder (must model syscalls, not libc) |
| `stripped` | no symbols; you work from raw addresses (`main` won't be named) |

**The run-vs-emulate call is the whole fork in the road.** `x86-64` Linux ELF on an `x86-64` Linux box → run it. `arm64` Mach-O on `x86-64` Linux → **emulate** (`playbooks/emulation.md`). Don't burn time chmod-ing a binary your kernel can't load.

> qemu-user runs *foreign-arch Linux ELF* (`qemu-aarch64 ./elf`), NOT Mach-O/PE. For Mach-O/PE the practical path is Unicorn emulation of the code + hooked imports, or a VM/wine.

---

## `strings` — signal, and traps

```bash
strings -n 5 ./chall | less
strings -n 4 ./chall | grep -iE 'flag|ctf|\{|\}|password|key|secret|wrong|correct|nice|win'
```

Look for:
- **Flag format** (`bronco{`, `flag{`, …) — but see decoys below.
- **Format strings** (`"%d %s"`, `"Score=%d"`) — reveal the program's variables and menus.
- **libc imports** (`fgets`, `printf`, `strtol`, `snprintf`) — the emulation hook list.
- **Crypto constants as text** rarely show; grep the *bytes* instead (see `crypto-in-rev.md`).
- **Compiler/version** (`GCC: (GNU) 15.2…`) — dates the binary, hints at mitigations.

### DECOY STRINGS — the #1 triage trap
Challenge authors plant fake flags: you'll see `bonco{almost_the...}` when the format is `bronco{`, or `flag{not_the_real_one}`. **A visible flag-string is guilty until proven innocent.** Confirm by finding the code that references it:

```bash
# ELF: find the xref to the string's address
objdump -d -M intel ./chall | grep -i "lea.*0x<straddr>"
# radare2: axt (find references to the string)
r2 -q -c 'aaa; axt @ 0x<straddr>' ./chall
```

If the only reference is on a branch that's never taken (a dead `if`, a "you almost had it" path), it's bait. The **real flag is COMPUTED** on the success path — go reverse that.

---

## Sections / layout

```bash
# ELF
readelf -SW ./chall            # sections: .rodata (const data), .data.rel.ro, .text
objdump -h ./chall
# Mach-O
r2 -q -c 'iS' ./chall          # __TEXT.__text, __TEXT.__const, __cstring, __DATA.__got
```

Flag material for COMPUTED challenges usually sits in a read-only const section (`.rodata`, `__TEXT.__const`) as an **encrypted blob** — you'll XOR/transform it at solve time with a key recovered from the logic. Note its address; you'll `ldr`/`lea` it later.

---

## Language/runtime detection (not everything is C)

| Sign | Runtime | Tooling |
|---|---|---|
| `libc.so.6`, plain ELF | C/C++ | objdump/gdb/ghidra |
| huge static ELF, `Go build ID`, `runtime.main` | **Go** | `strings|grep 'go1\.'`; ghidra + Go plugin; symbols often present |
| `.NET`, `mscoree`, `#~` stream | **.NET** | ILSpy / dnSpy / `monodis` — near-source decompile |
| `PK\x03\x04` + `.class` | **Java** | unzip jar → `procyon`/`cfr`/`jd` decompile |
| `#!/usr/bin/python`, `.pyc`, `PYZ` | **Python** (PyInstaller) | `pyinstxtractor` → `decompyle3`/`uncompyle6` |
| UPX header, tiny sections | **packed** | `upx -d` (or dump from memory) |

For managed runtimes (.NET/Java/Python) you usually get *near-source* back — that's a different, easier game than native asm. See `reference/formats.md`.

---

## Output of triage → next move

```
STORED flag, confirmed live   → read it, transform if lightly obfuscated. Done.
CHECKED (compare/keygen)      → playbooks/static-recon.md  (invert the validator)
COMPUTED (win to derive)      → read the win gate; then:
     runnable                 → playbooks/solving.md   (drive with stdin, brute)
     not runnable             → playbooks/emulation.md (Unicorn)  + scripts/emu_template.py
hash-gated input              → reference/crypto-in-rev.md + scripts/hash_invert.c
```
