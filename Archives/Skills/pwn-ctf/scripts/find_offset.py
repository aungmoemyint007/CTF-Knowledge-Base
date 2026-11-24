#!/usr/bin/env python3
"""
find_offset.py — measure a runtime stack offset with headless batch gdb.

The problem this solves: you have an arbitrary-write into the stack (e.g. via a
tcache-poison alloc over `environ`), and you need the constant delta from the
leaked value (*environ) to the saved-return / saved-rbp slot of some function
frame, WITHOUT an interactive terminal (CI, sandbox, remote box).

It drives the target with a scripted stdin, breaks at a chosen instruction,
and prints: libc base, *environ, $rbp, and the deltas you plug into the exploit.

Usage:
    find_offset.py <binary> --brk 0x1c44 --stdin-file drive.txt
    find_offset.py <binary> --brk-sym main --environ-off 0x222200 --stdin '1\n0\n256\n...'

Key flags:
    --brk 0xADDR        break at binary-relative addr (PIE-rebased automatically)
    --brk-sym NAME      break at a symbol instead (non-stripped)
    --environ-off 0x..  libc offset of `environ` (default: read from --libc)
    --libc PATH         libc to read environ offset from (default ./libc.so.6)
    --stdin STR         inline stdin (use \n); or --stdin-file PATH
    --extra 'CMD'       extra gdb command(s), ';'-separated, run at the breakpoint

What you get:
    LIBCBASE / ENVIRON_VAL / RBP / RETSLOT(rbp+8)
    ENV->RBP  = *environ - rbp        <- for allocating over saved rbp (16-aligned)
    ENV->RET  = *environ - (rbp+8)    <- for allocating over saved return address

Gotcha it encodes: this libc enforces the tcache 16-alignment check, so you
usually target the (16-aligned) saved *rbp* slot and prepend 8 junk bytes so
the ROP lands on rbp+8. ENV->RBP is the number you want in that case.
"""
import argparse, os, subprocess, sys, tempfile, textwrap


def libc_environ_off(libc_path):
    try:
        from pwn import ELF
        return ELF(libc_path, checksec=False).sym["environ"]
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("binary")
    ap.add_argument("--brk", help="binary-relative break addr, e.g. 0x1c44")
    ap.add_argument("--brk-sym", help="break at symbol name")
    ap.add_argument("--environ-off", help="libc offset of environ (hex)")
    ap.add_argument("--libc", default="./libc.so.6")
    ap.add_argument("--stdin", help="inline stdin, use \\n")
    ap.add_argument("--stdin-file")
    ap.add_argument("--extra", default="", help="extra gdb cmds at bp, ';'-sep")
    a = ap.parse_args()

    if not (a.brk or a.brk_sym):
        ap.error("need --brk or --brk-sym")

    env_off = int(a.environ_off, 16) if a.environ_off else libc_environ_off(a.libc)
    if env_off is None:
        ap.error("could not get environ offset; pass --environ-off")

    # stdin driver
    if a.stdin_file:
        in_path = a.stdin_file
    else:
        payload = (a.stdin or "").encode().decode("unicode_escape")
        fd, in_path = tempfile.mkstemp(prefix="drive_")
        os.write(fd, payload.encode()); os.close(fd)

    brk = f'break *$rebase({a.brk})' if a.brk else f'break {a.brk_sym}'
    extra = "\n".join(f'gdb.execute({c!r})' for c in a.extra.split(";") if c.strip())

    gpy = textwrap.dedent(f"""
        import gdb
        ENV_OFF = {env_off}
        gdb.execute("set pagination off")
        gdb.execute({brk!r})
        gdb.execute("run")
        try:
            {extra or 'pass'}
            maps = gdb.execute("info proc mappings", to_string=True)
            lb = [int(l.split()[0],16) for l in maps.splitlines() if 'libc' in l and '.so' in l][0]
            env = int(gdb.parse_and_eval("*(unsigned long*)0x%x" % (lb+ENV_OFF))) & (2**64-1)
            rbp = int(gdb.parse_and_eval("$rbp")) & (2**64-1)
            gdb.write("LIBCBASE 0x%x\\n" % lb)
            gdb.write("ENVIRON_VAL 0x%x\\n" % env)
            gdb.write("RBP 0x%x\\n" % rbp)
            gdb.write("RETSLOT 0x%x\\n" % (rbp+8))
            gdb.write("ENV->RBP 0x%x\\n" % (env - rbp))
            gdb.write("ENV->RET 0x%x\\n" % (env - (rbp+8)))
        except Exception as e:
            gdb.write("ERR %r\\n" % (e,))
        gdb.execute("quit")
    """)

    fd, gpath = tempfile.mkstemp(prefix="off_", suffix=".py"); os.write(fd, gpy.encode()); os.close(fd)
    try:
        with open(in_path, "rb") as fin:
            out = subprocess.run(
                ["gdb", "-q", "-nx", "-batch", "-x", gpath, a.binary],
                stdin=fin, capture_output=True, timeout=60,
            )
        text = (out.stdout + out.stderr).decode(errors="replace")
        keep = [ln for ln in text.splitlines()
                if any(k in ln for k in ("LIBCBASE", "ENVIRON_VAL", "RBP", "RETSLOT", "ENV->", "ERR"))]
        print("\n".join(keep) if keep else text)
        print("\n[i] ENV->RBP = alloc target for the 16-aligned saved-rbp slot "
              "(prepend 8 junk bytes; ROP starts at rbp+8).")
    finally:
        os.unlink(gpath)
        if not a.stdin_file:
            os.unlink(in_path)


if __name__ == "__main__":
    main()
