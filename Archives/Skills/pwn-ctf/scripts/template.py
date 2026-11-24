#!/usr/bin/env python3
"""
template.py — starting point for a userland pwn exploit.

Fill in the menu wrappers and the exploit body. Run modes:
    python3 exploit.py                 # local process
    python3 exploit.py GDB             # local under gdb (needs a terminal / tmux)
    python3 exploit.py REMOTE host:port
    python3 exploit.py PLT             # populate PLT even without distutils

Conventions learned the hard way (see reference/gotchas.md):
  * sla() appends a newline — ONLY use it for line-based reads (scanf/fgets/atoi-of-line).
    If a field is read with an exact-length read(fd, buf, n), use sa()/s() (raw, no newline)
    or the menu desyncs silently and everything after drifts.
  * Fixed-size name/title reads: always send >= that many bytes.
  * Convert indices/sizes with str(x).encode(), never f-strings with bytes.
"""
import sys, warnings
from pwn import *

warnings.simplefilter("ignore", BytesWarning)

exe  = args.BIN or "./chall"
elf  = context.binary = ELF(exe, checksec=False)
libc = ELF(args.LIBC or "./libc.so.6", checksec=False)
context.terminal = ["tmux", "splitw", "-h"]     # used by args.GDB
# context.log_level = "debug"

GDB_SCRIPT = """
# break *$rebase(0x0000)
continue
"""

def start():
    if args.REMOTE:
        host, port = args.REMOTE.split(":")
        return remote(host, int(port))
    if args.GDB:
        return gdb.debug([exe], gdbscript=GDB_SCRIPT)
    return process([exe])

# ---- tube shorthands ----
p   = start()
sla = lambda d, x: p.sendlineafter(d, x if isinstance(x, bytes) else str(x).encode())
sa  = lambda d, x: p.sendafter(d, x)
sl  = lambda x: p.sendline(x)
s   = lambda x: p.send(x)
ru  = lambda d: p.recvuntil(d)
rl  = lambda: p.recvline()
rn  = lambda n: p.recv(n)

# ---- safe-linking (glibc >= 2.32) ----
def protect(pos, ptr):   return ptr ^ (pos >> 12)   # mangle fd for a chunk that will live at `pos`
def reveal(pos, val):    return val ^ (pos >> 12)

# ======================================================================
# MENU WRAPPERS — edit to match the target. Example (a notes/heap app):
# ----------------------------------------------------------------------
# def add(i, size, data=b"A"*8):
#     sla(b">", 1); sla(b"index:", i); sla(b"size:", size); sla(b"title:", data)
# def show(i):
#     sla(b">", 2); sla(b"index:", i)
# def edit(i, ln, data):           # content read is EXACT-length -> sa(), not sla()
#     sla(b">", 3); sla(b"index:", i); sla(b"length:", ln); sa(b"content:", data)
# def free(i):
#     sla(b">", 6); sla(b"index:", i)
# ======================================================================


def exploit():
    # 1) LEAK ----------------------------------------------------------
    #    heap leak (safe-linked fd of a freed tcache chunk), then libc
    #    leak (unsorted-bin fwd ptr = main_arena+X -> libc.address = leak - OFF).
    #    heap_base = (u64(leak) << 8) - 0x... when only 5 bytes print.
    # libc.address = leak - OFF ; log.success("libc %#x", libc.address)

    # 2) GADGETS -------------------------------------------------------
    # rop = ROP(libc)
    # pop_rdi = rop.find_gadget(["pop rdi","ret"]).address
    # pop_rsi = rop.find_gadget(["pop rsi","ret"]).address
    # pop_rdx = ... ; pop_rax = ... ; syscall = ...

    # 3) CORRUPT + CONTROL --------------------------------------------
    #    tcache poison -> arbitrary alloc -> write ROP over a saved return
    #    (prefer a frame ABOVE the writer's, e.g. main's, to avoid self-kill;
    #     see reference/gotchas.md "frame collision").

    # 4) WIN -----------------------------------------------------------
    #    - non-seccomp: one_gadget / system("/bin/sh")
    #    - seccomp ORW: openat(flag)->read->write  (playbooks/seccomp-orw.md)

    p.interactive()


if __name__ == "__main__":
    exploit()
