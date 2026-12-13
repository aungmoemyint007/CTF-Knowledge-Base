---
name: pwn-debug
description: Fast, evidence-driven debugging for authorized pwn and binary-exploitation challenges. Use when an ELF crashes, hangs, desynchronizes, behaves differently under GDB, needs a cyclic-offset measurement, fails at a heap allocator check, or when a local exploit works inconsistently or fails remotely. Starts with scripts/debug.py for bounded triage, then runs REPRODUCE -> LOCATE -> EXPLAIN -> FIX -> VERIFY with GDB/GEF/pwndbg and hands the proven primitive back to pwn-ctf.
---

# Pwn Debug

Debug one failure at a time. Produce a minimal reproducer, a precise root cause, and one verified correction before returning to exploit construction.

## Choose the cheapest debugger

| Question | First choice | Fallback |
|---|---|---|
| tcache/fastbin/heap metadata | pwndbg (`bins`, `vis`) | GEF (`heap chunks`, `heap bins`) |
| mappings, leaks, pointers, watchpoints | GEF (`vmmap`, `telescope`) | pwndbg (`vmmap`, `tel`) |
| cyclic offset, registers, stack | pwndbg | GEF |
| deterministic CI/batch evidence | plain GDB | either plugin in batch mode |

Detect the installed plugin once, then use only commands needed for the current hypothesis. If a plugin command errors, fall back immediately instead of debugging the debugger.

## Scope

Work only on CTFs, owned binaries, and authorized targets. Prefer the Kali WSL environment and the challenge-provided binary, libc, and loader. Preserve original files; patch a working copy.

## Pipeline

Track the current state explicitly:

```text
INTAKE -> REPRODUCE -> LOCATE -> EXPLAIN -> FIX -> VERIFY -> HANDOFF
```

Do not skip forward. If new evidence contradicts the current explanation, return to LOCATE.

### 1. INTAKE

Record the exact binary path, SHA-256, architecture, protections, libc/loader, invocation, input source, expected behavior, and observed behavior. Run the parent `pwn-ctf/scripts/recon.sh` when available.

State one debug target, such as: `Find why the second malloc aborts` or `Measure the saved-RIP offset`. Do not debug the whole exploit at once.

### 2. REPRODUCE

Reduce the failure to the shortest deterministic command or input file. Re-run it twice outside GDB before analysis. Save binary input as bytes, not pasted terminal text.

For the fast path, run `python3 scripts/debug.py ./chall --stdin input.bin --timeout 3 --`. It reports `OK`, `EXIT_FAILURE`, or `HANG`, limits output to tails, and automatically takes a concise GDB snapshot only for failures. Add `--json` for machine-readable agent handoff; use `--gdb never` to suppress debugger startup or `--gdb always` to force it.

For a crash snapshot, run:

```bash
scripts/gdb-crash.sh ./chall input.bin -- [program arguments]
```

If the process hangs, use a breakpoint immediately before the suspected read/loop and inspect pending input. If the menu drifts, audit every send against the corresponding `read`, `fgets`, or `scanf` call.

### 3. LOCATE

Stop at the first bad state, not the final SIGSEGV. Use watchpoints or allocator breakpoints to move backward from the crash.

Collect only the evidence needed for the failure class:

- stack: signal, PC, SP, registers, backtrace, nearby instructions, cyclic offset;
- heap: crashing allocator call, chunk header, bin state, raw and decoded safe-linked pointer;
- format string: argument index, emitted byte count, target value before/after each write;
- I/O: exact bytes sent/received and the callee's requested read length;
- remote-only: binary/libc/ld hashes, environment differences, and leak arithmetic.

Read [references/crash-signatures.md](references/crash-signatures.md) for the shortest confirming probe.

### 4. EXPLAIN

Write a falsifiable sentence:

```text
At <instruction/function>, <state> violates <required invariant> because <earlier action>; <probe> proves it.
```

Separate facts from hypotheses. Never change an offset, add sleeps, or add retries without explaining why that change should affect the observed state.

### 5. FIX

Make the smallest correction in the challenge-local exploit or driver. Typical fixes include the correct raw-vs-line send, an aligned target, a corrected PIE/libc base, a stable leak, or a reordered heap operation.

Do not weaken assertions. Add an assertion around the newly proven invariant when practical.

### 6. VERIFY

Re-run the minimal reproducer, then the full local exploit. For nondeterministic heap or race behavior, require at least 5 clean runs. For a remote mismatch, prove the supplied libc/loader is actually used before changing exploit logic.

Report:

```text
Root cause:
Evidence:
Correction:
Verification:
Next pwn stage:
```

### 7. HANDOFF

Return to `pwn-ctf` with the corrected exploit and a named primitive: leak, arbitrary read/write, control-flow overwrite, or ORW/shell execution. Bank reusable lessons using the parent skill's solve ritual only after the challenge is solved.

Before handoff, clean transient debug state: close GDB/tmux, remove core dumps and temporary payloads, redact tokens/secrets from the evidence ledger, and retain only the minimal reproducible input plus the root-cause note.

## Loop rules

- Run one probe per hypothesis.
- Prefer batch GDB for reproducibility; use interactive GEF/pwndbg when heap state or stepping requires it.
- Use exact addresses from the debugger and exact arithmetic from Python/tool output.
- Keep a short evidence ledger in the challenge directory: `fact`, `hypothesis`, `probe`, `result`, `next`.
- Timebox blind inspection to five minutes. If no new evidence appears, improve the reproducer or move the breakpoint earlier.
- Never call a crash fixed because execution moved farther; verify the violated invariant is restored.

## Resources

- `scripts/debug.py`: bounded runner and concise failure snapshot for pipeline use.
- `scripts/gdb-crash.sh`: collect a headless crash snapshot with optional stdin and arguments.
- `references/crash-signatures.md`: map common symptoms to the first useful probe.
- Reuse `pwn-ctf/scripts/find_offset.py`, `gdbtmux.sh`, and `reference/debugging.md` for deeper work.
