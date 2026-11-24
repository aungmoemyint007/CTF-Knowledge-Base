"""
connect.py — robust client for `nc`-style crypto CTF services.

Handles the three things that silently waste time on these boxes (see gotchas.md):
  1. BLOCK-BUFFERED stdout: challenges using bare print() over a socket buffer all
     output — nothing arrives until you send input (often only flushes at exit).
     => send first, then read to EOF; don't wait for a prompt you'll never see.
  2. PROMPT WITHOUT NEWLINE: input("...?") emits no '\n', so the first data line
     arrives glued to the prompt text ("...want? DATA"). => strip known prompts.
  3. RATE LIMITING: rapid reconnects return instant EOF (0 bytes). => retry w/ backoff.

Usage as a library:
    from connect import interact
    text = interact("0.cloud.chals.io", 16474,
                    sends=["0\n", "320\n", "3\n"],
                    strip_prompts=["How many list-scrambles do you want?",
                                   "How many random-letter-pickings do you want?",
                                   "How many flag encryptions do you want?"])

Or pwntools-style if you prefer that ecosystem:
    from pwn import remote; io = remote(host, port)   # then io.sendline / io.recvall

Also exposes local_sim(fn) to test a solver against a locally-reproduced challenge
before spending remote attempts — the single most valuable habit in crypto CTF.
"""
import socket, time


def interact(host, port, sends, *, strip_prompts=(), send_delay=0.4,
             read_timeout=40, tries=6, backoff=5, until=b""):
    """Connect, send `sends` (list of str/bytes) with small delays, read to EOF.
    Retries up to `tries` times if the response is empty (rate limit).
    `until`: optional marker; stop early once seen. Returns decoded text (prompts stripped)."""
    payload = [s.encode() if isinstance(s, str) else s for s in sends]
    for attempt in range(tries):
        try:
            s = socket.create_connection((host, port), timeout=25)
        except OSError as e:
            print(f"[!] connect failed ({e}), retry {attempt}"); time.sleep(backoff); continue
        s.settimeout(read_timeout)
        for chunk in payload:
            s.sendall(chunk); time.sleep(send_delay)
        data = b""
        try:
            while True:
                c = s.recv(65536)
                if not c:
                    break
                data += c
                if until and until in data:
                    break
        except socket.timeout:
            pass
        s.close()
        if data and (not until or until in data):
            text = data.decode(errors="replace")
            for p in strip_prompts:
                text = text.replace(p, "\n")
            return text
        print(f"[!] empty/incomplete response, retry {attempt}")
        time.sleep(backoff)
    raise RuntimeError("no usable response after retries")


def lines_of(text, *, exact_len=None, charset=None, hexonly=False, min_len=1):
    """Filter helper for parsing service output into the lines you want."""
    out = []
    for ln in text.splitlines():
        ln = ln.strip()
        if not ln or len(ln) < min_len:
            continue
        if exact_len is not None and len(ln) != exact_len:
            continue
        if charset is not None and not all(c in charset for c in ln):
            continue
        if hexonly and (len(ln) % 2 or not all(c in "0123456789abcdefABCDEF" for c in ln)):
            continue
        out.append(ln)
    return out


def local_sim(build_and_check):
    """Run a callable that reproduces the challenge locally (known flag/seed) and
    asserts the solver recovers it. Returns whatever the callable returns.
    Habit: always local_sim() green before touching the remote."""
    print("[*] local simulation...")
    r = build_and_check()
    print("[+] local simulation PASSED")
    return r


if __name__ == "__main__":
    import sys
    if len(sys.argv) >= 3:
        host, port = sys.argv[1], int(sys.argv[2])
        print(interact(host, port, sends=[l + "\n" for l in sys.argv[3:]]))
    else:
        print(__doc__)
