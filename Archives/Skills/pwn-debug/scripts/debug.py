#!/usr/bin/env python3
"""Bounded challenge runner for fast crash/hang triage.

Run inside Kali/WSL. It intentionally emits a small evidence record; use
gdb-crash.sh only when a full snapshot is required.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path


TAIL = 4000


def tail(data: bytes) -> str:
    text = data.decode("utf-8", errors="replace")
    return text[-TAIL:] if len(text) > TAIL else text


def plugin_name(gdb: str) -> str:
    for name in ("pwndbg", "GEF"):
        probe = subprocess.run(
            [gdb, "-q", "-nx", "-batch", "-ex", f"help {name}"],
            capture_output=True,
            text=True,
            timeout=3,
            check=False,
        )
        if probe.returncode == 0 and name.lower() in probe.stdout.lower():
            return name
    return "plain-gdb"


def gdb_snapshot(binary: str, argv: list[str], stdin_path: str | None, timeout: float) -> tuple[str, str]:
    gdb = shutil.which("gdb")
    if not gdb:
        return "unavailable", "gdb not found"
    plugin = plugin_name(gdb)
    commands = [
        "set pagination off",
        "set confirm off",
        "set disassembly-flavor intel",
        "handle SIGALRM nostop noprint pass",
        "set print elements 0",
        "run" + (f" < {stdin_path}" if stdin_path else ""),
        'printf "\\n=== concise stop ===\\n"',
        "info program",
        "info registers",
        "x/6i $pc",
        "bt 6",
        "x/12gx $sp",
    ]
    # Keep plugin-specific output small and useful. Avoid `context`, which can flood logs.
    if plugin == "GEF":
        commands += ["vmmap"]
    elif plugin == "pwndbg":
        commands += ["vmmap"]
    args = [gdb, "-q", "-nx", "-batch"]
    for command in commands:
        args += ["-ex", command]
    args += ["--args", binary, *argv]
    try:
        result = subprocess.run(args, capture_output=True, text=True, timeout=timeout, check=False)
    except subprocess.TimeoutExpired:
        return plugin, "gdb snapshot timed out"
    return plugin, tail((result.stdout + "\n" + result.stderr).encode())


def main() -> int:
    parser = argparse.ArgumentParser(description="bounded crash/hang triage for CTF binaries")
    parser.add_argument("binary", type=Path)
    parser.add_argument("--stdin", dest="stdin_file", default=None, help="input file; omit for empty stdin, - for stdin")
    parser.add_argument("--timeout", type=float, default=3.0)
    parser.add_argument("--gdb", choices=("auto", "never", "always"), default="auto")
    parser.add_argument("--json", action="store_true", help="emit one JSON evidence record")
    raw_args = sys.argv[1:]
    separator = raw_args.index("--") if "--" in raw_args else len(raw_args)
    ns = parser.parse_args(raw_args[:separator])
    argv = raw_args[separator + 1 :]
    if not ns.binary.is_file():
        parser.error(f"binary not found: {ns.binary}")

    stdin_data: bytes | None = None
    if ns.stdin_file == "-":
        stdin_data = sys.stdin.buffer.read()
    elif ns.stdin_file:
        stdin_data = Path(ns.stdin_file).read_bytes()

    with tempfile.TemporaryDirectory(prefix="codex-debug-") as tmp:
        stdin_path = None
        if stdin_data is not None:
            stdin_path = str(Path(tmp) / "input.bin")
            Path(stdin_path).write_bytes(stdin_data)
        started = time.monotonic()
        try:
            result = subprocess.run(
                [str(ns.binary), *argv],
                input=stdin_data,
                capture_output=True,
                timeout=ns.timeout,
                check=False,
            )
            status = "OK" if result.returncode == 0 else "EXIT_FAILURE"
            sig = signal.Signals(-result.returncode).name if result.returncode < 0 else None
        except subprocess.TimeoutExpired as exc:
            result = None
            status, sig = "HANG", None
            out, err = exc.stdout or b"", exc.stderr or b""
        elapsed = round(time.monotonic() - started, 3)

        if result is not None:
            out, err = result.stdout, result.stderr
        needs_gdb = ns.gdb == "always" or (ns.gdb == "auto" and status in {"HANG", "EXIT_FAILURE"})
        plugin, snapshot = ("not-run", "")
        if needs_gdb:
            plugin, snapshot = gdb_snapshot(str(ns.binary), argv, stdin_path, max(ns.timeout, 3.0))

        record = {
            "status": status,
            "returncode": result.returncode if result is not None else None,
            "signal": sig,
            "elapsed_s": elapsed,
            "binary": str(ns.binary),
            "args": argv,
            "debugger": plugin,
            "stdout_tail": tail(out),
            "stderr_tail": tail(err),
            "gdb_tail": snapshot,
        }
        if ns.json:
            print(json.dumps(record, ensure_ascii=False))
        else:
            print(f"status={status} rc={record['returncode']} signal={sig or '-'} elapsed={elapsed}s debugger={plugin}")
            for label in ("stdout_tail", "stderr_tail", "gdb_tail"):
                value = record[label]
                if value:
                    print(f"\n=== {label} ===\n{value}")
        return 0 if status == "OK" else 1


if __name__ == "__main__":
    raise SystemExit(main())
