---
name: rev-ida-debug
description: Fast pipeline-style reverse engineering of authorized CTF binaries through IDA MCP. Use when the user provides a crackme, stripped binary, key checker, runtime flag decoder, state machine, VM, or pwn binary whose logic should be recovered in IDA. Requires an explicit IDA load handshake: identify the exact binary, ask the user to load it in IDA and enable IDA MCP, wait for confirmation, verify the active database, then run SURVEY -> ANCHOR -> TRACE -> MODEL -> PROVE -> SOLVE while renaming, typing, and commenting the IDB.
---

# Rev IDA Debug

Turn IDA into a shared, stateful reversing notebook. Ask for the IDA handoff before making MCP analysis calls, then build understanding through small evidence-producing queries.

## Fast tool routing

- **IDA MCP:** use after the load handshake for names, xrefs, decompilation, types, and data-flow.
- **radare2 (r2):** use immediately for cheap format/strings/sections/disassembly checks, Mach-O, or when IDA MCP is unavailable.
- **GDB + pwndbg/GEF:** use for runtime input, breakpoints, memory/register state, and crash confirmation. Prefer pwndbg for compact state/heap views and GEF for mappings/telescope/watchpoints.
- **Unicorn/QEMU:** use only when the binary cannot run natively.

Do not wait on IDA for facts r2 or GDB can answer in one command. Do not make MCP calls until the user confirms the exact binary is loaded.

## Scope

Work only on CTFs, crackmes, owned software, and authorized research targets. Do not assist piracy or unauthorized cracking.

## Mandatory IDA handoff

First identify the exact local binary path and, when possible, its SHA-256 and architecture. Then ask the user:

```text
Please open IDA, load <exact binary>, wait for auto-analysis to finish, enable the IDA MCP server, and reply "ready".
```

Pause the IDA workflow until the user replies. This is a required handshake, not a background status message. Do not ask again if the current MCP session is already healthy and its loaded database unambiguously matches the target.

After `ready`:

1. Discover the available IDA MCP tools instead of assuming one server's tool names.
2. Call the health/status or binary-summary tool.
3. Verify filename, format, architecture, image base, and target identity. If the wrong database is loaded, stop and ask the user to load the named binary.
4. Wait for auto-analysis if functions/xrefs are still incomplete.

If MCP remains unavailable, say exactly what failed once, preserve the handoff state, and continue with `rev-ctf` CLI triage only if the user wants the fallback.

## Pipeline

```text
HANDSHAKE -> SURVEY -> ANCHOR -> TRACE -> MODEL -> PROVE -> SOLVE -> VERIFY
```

Maintain a compact ledger after every probe:

```text
Fact | Hypothesis | Next IDA query | Result
```

### 1. SURVEY

Collect metadata, entry points, imports, strings, segments, function list, and likely compiler/runtime. Classify the goal as STORED, CHECKED, or COMPUTED. Ignore library noise.

Use the fastest easy-challenge path first:

```text
interesting string -> xrefs -> caller -> decompile -> success/failure branch
input import -> callers -> validator -> compare/transform
output/flag string -> xrefs -> gate -> predecessor conditions
```

### 2. ANCHOR

Find and rename only the first anchors: `main`, input function, validator/dispatcher, success path, failure path, and flag/decrypt routine. Add short comments containing evidence, not guesses.

Prefer decompilation. Request raw disassembly for exact signedness, width, flags, indirect calls, or suspicious decompiler output.

### 3. TRACE

Trace user-controlled data forward from input and trace the success/flag path backward. Use xrefs, callers/callees, data-flow tools, and basic blocks. Stop when both traces meet at the decisive gate.

Do not decompile the entire program. On a large function, query a compact profile or bounded range first.

### 4. MODEL

Turn repeated offsets into structs, stack variables, enums, and named globals. Apply types and force/re-request decompilation. For a VM, define opcode/state tables before interpreting handlers. For crypto, extract exact constants and byte arrays with data-reading tools.

Write the condition in one sentence:

```text
The flag is <STORED/CHECKED/COMPUTED>; <input/state> reaches <gate>, which requires <exact condition>.
```

### 5. PROVE

Confirm the model with the cheapest decisive test:

- read the referenced data for a stored value;
- invert and replay a checker in a small script;
- patch a working copy or force a branch only as a diagnostic;
- use IDA debugger MCP tools when the target is runnable and the debugger extension is active;
- otherwise use GDB, Wine, QEMU, or the `rev-ctf` emulator path.

A forced success branch proves path reachability, not the correct input. Recover the real condition unless the challenge explicitly asks only for a patch.

### 6. SOLVE

Create a deterministic `solve.py` or input file that reproduces the solution without IDA. Keep addresses, constants, and transforms named. Use IDA comments/bookmarks to mark the input, gate, algorithm, and flag path.

### 7. VERIFY

Run the solver from clean state and confirm the exact expected flag or accepted input. Report:

```text
Classification:
Input path:
Decisive gate:
Recovered algorithm/condition:
Solver:
Verification:
IDA annotations made:
```

Return to `rev-ctf` for emulation, hash inversion, challenge solve logging, and reusable lesson banking.

Before handoff, clean transient state: close debugger/r2/IDA sessions as appropriate, remove temporary dumps and brute-force output, redact secrets from notes, and preserve only intentional IDB annotations plus the minimal solver evidence.

## Speed and correctness rules

- Rename and type only after evidence; correct names compound decompiler quality, wrong names compound confusion.
- Use IDA data/conversion tools for bytes, integers, offsets, and base conversions.
- Cross-check decompiler output against assembly around signed comparisons, shifts, rotates, and pointer arithmetic.
- Run one query per hypothesis and state what result would confirm or reject it.
- Timebox a dead-end function to five minutes, then return to xrefs and the success/input anchors.
- Save the IDB after meaningful annotations if the MCP exposes a save operation.

Read [references/ida-query-playbook.md](references/ida-query-playbook.md) for capability-based query selection across different IDA MCP implementations.
