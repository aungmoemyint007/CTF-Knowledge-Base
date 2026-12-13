# Binary formats — the facts that bite

What you need to know per format to *load it into an emulator* or *read its data correctly*. Getting these wrong produces silent garbage (wrong pointers, misread varargs), not a crash.

---

## ELF (Linux)

- **Load base:** non-PIE loads at its `p_vaddr` (e.g. `0x400000`); PIE is slid (pick your own base when emulating, e.g. `0x400000` or `0x555555554000`).
- **File offset ↔ vaddr:** for the main segment, `vaddr = load_base + (paddr - segment_file_off) + segment_vaddr_off`. In practice: map the whole file at `load_base` and section vaddrs line up (most CTF ELFs are simple).
- **Imports:** PLT stubs (`func@plt`) jump through the GOT. To emulate, hook at the PLT stub address (or fill GOT with sentinels you trap).
- **Const data:** `.rodata` (read-only), `.data.rel.ro` (relocated pointers). Encrypted flag blobs live in `.rodata`.
- **Static ELF:** no libc to hook — you must emulate **syscalls** (`svc`/`syscall`) instead. Much more work; prefer qemu-user for foreign-arch static ELF (`qemu-aarch64 ./elf`).

---

## Mach-O (macOS) — the gotcha-rich one

- **Load base:** typically `0x100000000`. Map the raw file there; `vaddr = 0x100000000 + file_offset` for the main `__TEXT`/`__DATA` (paddr from `r2 -c iS` + base). This "map whole file at base" trick worked cleanly for dog-sim.
- **Sections you care about:**
  - `__TEXT.__text` — code
  - `__TEXT.__const` — encrypted blobs, SIMD key tables
  - `__TEXT.__cstring` — C strings
  - `__TEXT.__stubs` — the import stubs (`ldr x16,[got]; br x16`) → **hook these addresses**
  - `__DATA_CONST.__got` — pointers bound at load (imports + data symbols like `_DefaultRuneLocale`, `__stdinp`, `__stdoutp`, `__stack_chk_guard`)
  - `__DATA_CONST.__const` — arrays of pointers (string tables, jump targets)

### Chained fixups (the pointer-encoding trap)
Modern Mach-O stores pointers in `__got`/`__const` as **chained-fixup entries**, NOT absolute addresses. You'll see values like:
```
0x0010000000001b52     # a rebase: real target = 0x100000000 | (0x…1b52 & 0xffffffff) = 0x100001b52
0x8010000000000005     # a bind (import #5) — resolved by dyld at load
```
**Before using any pointer from `__const`/`__got` in your emulator, rebase it:**
```python
real = BASE | (raw & 0xffffffff)      # for rebases (the common case in CTF data tables)
```
Bind entries (`0x8010…`) are imports — you hook the corresponding stub instead. Forgetting to rebase = your string-table pointers point to nonsense = printf prints garbage or faults.

### Data symbols in the GOT (set these up when emulating)
`_DefaultRuneLocale`, `__stdinp`, `__stdoutp`, `__stack_chk_guard` are read through the GOT. Point them at scratch memory you control:
- `__stdinp`/`__stdoutp` → any nonzero dummy FILE* (your fgets/fflush hooks ignore it)
- `__stack_chk_guard` → a fixed canary value (must be consistent between set and check)
- `_DefaultRuneLocale` → a fake rune table for `isalpha`/`__maskrune` (build a 256-entry type array; set the ALPHA bit for letters). dog-sim's `speak` normalizer needed this.

---

## PE (Windows)

- **Load base:** `ImageBase` from the optional header (often `0x140000000` for x64).
- **Imports:** IAT (Import Address Table) — hook at the IAT thunk or the resolved API.
- Running on Linux: `wine` for simple console PEs; otherwise Unicorn + hooked Win32 APIs (heavier — `GetStdHandle`, `ReadFile`, `WriteFile`, `printf` from msvcrt).

---

## Calling conventions (get these right or your hooks read wrong args)

| ABI | Integer args | Varargs | Return |
|---|---|---|---|
| SysV x86-64 (Linux ELF) | rdi, rsi, rdx, rcx, r8, r9 | same registers then stack | rax |
| AArch64 AAPCS (Linux arm64) | x0–x7 | x0–x7 then stack | x0 |
| **Apple arm64 (Mach-O)** | x0–x7 | **variadic args ALWAYS on the stack** | x0 |
| Microsoft x64 (PE) | rcx, rdx, r8, r9 | stack (shadow space) | rax |

### The Apple-varargs trap (cost real time on dog-sim)
On **Apple arm64**, `printf`/`snprintf` pass the *named* args in registers but every **variadic** arg on the **stack**. The compiler emits `str x8, [sp]` before the call. A hook that reads varargs from x1–x7 (the Linux way) prints garbage. Read them from `[sp], [sp+8], [sp+0x10], …`:
```python
def stack_args(mu, n):
    sp = mu.reg_read(UC_ARM64_REG_SP)
    return [int.from_bytes(mu.mem_read(sp+8*i, 8), 'little') for i in range(n)]
```
(Linux arm64 uses registers-then-stack for varargs; Apple is stack-only. Know which you're on.)

---

## Managed runtimes — near-source, different game

| Runtime | Extract | Decompile |
|---|---|---|
| **.NET** | it's already IL | `ilspycmd`, ILSpy, dnSpy, `monodis` |
| **Java** | `unzip chall.jar` | `cfr chall.jar`, `procyon`, `jd-cli` |
| **Python (PyInstaller)** | `pyinstxtractor chall` | `decompyle3`/`uncompyle6` the `.pyc` (match Python version) |
| **Go** | native ELF, but symbols usually present | ghidra + `golang_loader_assist`; `strings|grep 'go1\.'` for version |

For these, the flag logic is readable almost as source — skip the asm playbooks, read the decompile, and invert the check directly.
