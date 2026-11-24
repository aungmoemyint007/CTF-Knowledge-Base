#!/usr/bin/env bash
# recon.sh — one-shot triage for a userland pwn challenge.
#
# Dumps everything you want to know before writing a single line of exploit:
#   file type / arch, checksec (RELRO/canary/NX/PIE), seccomp filter (ORW?),
#   libc version + key offsets, RUNPATH, the interesting PLT calls, and a
#   starter gadget set from the provided libc.
#
# Usage:
#   recon.sh <binary> [libc.so.6]
#
# Notes:
#   - If a libc is given (or auto-found next to the binary), gadgets + version
#     are pulled from it. Otherwise gadgets come from the binary itself.
#   - seccomp dump needs the binary to actually install a filter early; if it
#     reads stdin first, feed it: SECCOMP_STDIN='1\n' recon.sh ./chall
set -uo pipefail

BIN="${1:-}"; [[ -n "$BIN" && -f "$BIN" ]] || { echo "usage: recon.sh <binary> [libc]"; exit 1; }
DIR="$(cd "$(dirname "$BIN")" && pwd)"
LIBC="${2:-}"
[[ -z "$LIBC" ]] && LIBC="$(ls "$DIR"/libc*.so* "$DIR"/libc.so.6 2>/dev/null | head -1)"

hr(){ printf '\n=== %s ===\n' "$*"; }

hr "FILE"
file "$BIN"

hr "CHECKSEC"
if command -v pwn >/dev/null 2>&1; then pwn checksec "$BIN" 2>&1
elif command -v checksec >/dev/null 2>&1; then checksec --file="$BIN" 2>&1
else echo "no checksec/pwn"; fi

hr "SECCOMP (ORW jail?)"
if command -v seccomp-tools >/dev/null 2>&1; then
  if [[ -n "${SECCOMP_STDIN:-}" ]]; then printf "$SECCOMP_STDIN" | seccomp-tools dump "$BIN" 2>&1 | head -60
  else seccomp-tools dump "$BIN" 2>&1 | head -60; fi
  echo "  (allowed openat/read/write only => ORW: see playbooks/seccomp-orw.md)"
else echo "seccomp-tools not installed (gem install seccomp-tools)"; fi

hr "RUNPATH / interpreter"
readelf -d "$BIN" 2>/dev/null | grep -iE "runpath|rpath" || echo "  (none — remote may use system libc)"
readelf -l "$BIN" 2>/dev/null | grep -i interpreter

hr "INTERESTING PLT CALLS"
objdump -d "$BIN" 2>/dev/null | grep -oE "<[a-z_]+@plt>" | sort -u \
  | grep -iE "system|execve|open|read|write|gets|scanf|printf|malloc|free|memcpy|strcpy|strcat|seccomp|mprotect|alarm" \
  | tr -d '<>' || echo "  (stripped/none)"

if [[ -n "$LIBC" && -f "$LIBC" ]]; then
  hr "LIBC: $LIBC"
  strings "$LIBC" | grep -m1 -iE "glibc [0-9]+\.[0-9]+" || echo "  (version string not found)"
  echo "  enforces unaligned-tcache check: $(strings "$LIBC" | grep -qc 'unaligned tcache' && echo YES || echo no)"
  python3 - "$LIBC" <<'PY' 2>/dev/null
import sys
try:
    from pwn import ELF
    l=ELF(sys.argv[1], checksec=False)
    for s in ("environ","__free_hook","__malloc_hook","system","str_bin_sh","_IO_2_1_stdout_"):
        try: print("  %-18s %#x"%(s, l.sym[s]))
        except Exception: pass
    try: print("  %-18s %#x"%("/bin/sh", next(l.search(b"/bin/sh"))))
    except Exception: pass
except Exception as e: print("  (pwntools ELF failed: %r)"%e)
PY

  hr "STARTER GADGETS (libc)"
  if command -v ROPgadget >/dev/null 2>&1; then
    ROPgadget --binary "$LIBC" 2>/dev/null > /tmp/.recon_gadgets.txt
    for g in "pop rdi ; ret" "pop rsi ; ret" "pop rdx ; ret" "pop rdx ; pop rbx ; ret" \
             "pop rax ; ret" "pop rcx ; ret" "syscall ; ret" "ret ; " "leave ; ret" \
             "mov qword ptr \[rdi\], rsi ; ret" "pop rsp ; ret"; do
      grep -m1 -E ": ${g%% ; }" /tmp/.recon_gadgets.txt 2>/dev/null
    done
    echo "  -- syscall;ret (byte-scan, needed if ROPgadget misses it) --"
    python3 - "$LIBC" <<'PY'
import sys,re
d=open(sys.argv[1],'rb').read()
m=re.search(b'\x0f\x05\xc3', d)   # syscall; ret  (file off ~= vaddr in most .so text)
print("  0x%x : syscall ; ret"%m.start() if m else "  (no 0f05c3 found)")
PY
  else echo "ROPgadget not installed (pip install ROPgadget)"; fi
fi

hr "NEXT"
cat <<'EOF'
  1. Pick the primitive: playbooks/methodology.md (Define->Recon->Leak->Corrupt->Control->Win)
  2. Heap?  playbooks/heap.md      Stack/ROP? playbooks/stack.md
  3. seccomp ORW?  playbooks/seccomp-orw.md
  4. Start from scripts/template.py ; measure offsets with scripts/find_offset.py
EOF
