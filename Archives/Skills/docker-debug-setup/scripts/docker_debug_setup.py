#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path


PACKAGES = {
    "alpine": {
        "web": "RUN apk add --no-cache bash curl wget busybox-extras bind-tools procps jq nano vim python3 py3-pip netcat-openbsd",
        "pwn": "RUN apk add --no-cache bash gdb gdbserver strace ltrace file binutils patchelf checksec python3 py3-pip procps netcat-openbsd",
        "rev": "RUN apk add --no-cache bash gdb strace ltrace file binutils radare2 python3 py3-pip xxd procps",
    },
    "debian": {
        "web": "RUN apt-get update && apt-get install -y --no-install-recommends bash curl wget dnsutils procps jq netcat-openbsd nano vim python3 python3-pip && rm -rf /var/lib/apt/lists/*",
        "pwn": "RUN apt-get update && apt-get install -y --no-install-recommends bash gdb gdbserver strace ltrace file binutils patchelf checksec python3 python3-pip procps netcat-openbsd && rm -rf /var/lib/apt/lists/*",
        "rev": "RUN apt-get update && apt-get install -y --no-install-recommends bash gdb strace ltrace file binutils radare2 python3 python3-pip xxd procps && rm -rf /var/lib/apt/lists/*",
    },
}


def detect_family(text: str) -> str:
    from_line = next((line for line in text.splitlines() if line.strip().lower().startswith("from ")), "")
    image = from_line.lower()
    if "alpine" in image:
        return "alpine"
    return "debian"


def insert_after_final_from(text: str, insertion: str) -> str:
    lines = text.splitlines()
    from_indexes = [i for i, line in enumerate(lines) if line.strip().lower().startswith("from ")]
    if not from_indexes:
        raise SystemExit("No FROM line found in Dockerfile")
    idx = from_indexes[-1] + 1
    new_lines = lines[:idx] + ["", "# Debug tooling added by docker-debug-setup", insertion, ""] + lines[idx:]
    return "\n".join(new_lines) + "\n"


def make_notes(kind: str, app_port: int | None) -> str:
    port_note = f"-p {app_port}:{app_port} " if app_port else ""
    ptrace = "--cap-add=SYS_PTRACE --security-opt seccomp=unconfined " if kind in {"pwn", "rev"} else ""
    inspect = "-p 9229:9229 " if kind == "web" else ""
    return f"""# Docker Debug Run Notes

Build manually:

docker build -f Dockerfile.debug -t <challenge_name> .

Run shell:

docker run --rm -it {ptrace}{port_note}{inspect}<challenge_name> sh

Run app normally:

docker run --rm -it {ptrace}{port_note}{inspect}<challenge_name>

Notes:
- For pwn/rev debugging, keep SYS_PTRACE and seccomp=unconfined so gdb/gdbserver works.
- For web Node debugging, run with NODE_OPTIONS='--inspect=0.0.0.0:9229' if needed and publish 9229.
- After you build it, give Codex the image name and desired run command.
"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("challenge_dir", type=Path)
    ap.add_argument("--kind", choices=["web", "pwn", "rev"], required=True)
    ap.add_argument("--dockerfile", default="Dockerfile")
    ap.add_argument("--app-port", type=int)
    args = ap.parse_args()

    challenge_dir = args.challenge_dir.resolve()
    dockerfile = challenge_dir / args.dockerfile
    if not dockerfile.exists():
        raise SystemExit(f"Missing Dockerfile: {dockerfile}")

    text = dockerfile.read_text()
    family = detect_family(text)
    debug_text = insert_after_final_from(text, PACKAGES[family][args.kind])

    out = challenge_dir / "Dockerfile.debug"
    notes = challenge_dir / "docker-debug-run-notes.txt"
    out.write_text(debug_text)
    notes.write_text(make_notes(args.kind, args.app_port))

    print(f"family={family}")
    print(f"wrote={out}")
    print(f"notes={notes}")
    print("build=docker build -f Dockerfile.debug -t <challenge_name> .")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
