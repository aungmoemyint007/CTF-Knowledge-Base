# IDA 9.4 + ida-pro-mcp — driving the decompiler from here

The user connects IDA for me; I reverse through **ida-pro-mcp** tools. This file is the working manual: what 9.4 gives us, the exact MCP tools, and the loop that turns a stripped binary into the bug + struct + protocol (see [reversing.md](reversing.md)) fast.

> Golden rule: **the MCP tools are the fast path, not objdump.** Decompile > disassemble. Rename as you learn so the pseudocode gets clearer each pass. Let the tools do base conversions and struct math — don't do arithmetic in my head.

---

## 0. Is it connected?

If ida-pro-mcp tools are exposed in the session (names below), use them. If not, say so and fall back to `objdump -d -M intel` / gdb — same answers, slower. Don't assume; the first call (`server_health` or `survey_binary`) confirms the bridge is live.

IDA **Free is NOT supported** by the MCP — needs Pro/Home 8.3+ (9.x recommended; 9.3/9.4 fine).

---

## 1. Why 9.4 matters for CTF (what changed since 8.x)

- **idalib headless** — load a binary as a library, no GUI. This is what `idalib-mcp` runs on; each DB lives in its own worker process. Means I can be handed a target and get pseudocode without anyone clicking through IDA. (Ships with IDA Home as of 9.4.)
- **Swift decompilation** — recovers `__swiftcall`, `__swiftself`/`__swiftasync`/`__swiftthrows` even on stripped binaries. Mach-O Swift crackmes are now readable.
- **Rust** — rustc version + crate list surfaced in the header, typed panic locations, Rust calling convention. Panic strings often leak the exact check.
- **Apple dyld shared cache** rebuilt (through iOS 27) — iOS/macOS targets extract cleanly.
- **New arch decompilers:** RISC-V (HEXRV/HEXRV64), nanoMIPS, Hexagon, WASM loader, full AArch64 SVE/SME2, TriCore. Fewer "objdump can't read this" dead ends.
- **Decompiler `try/catch` emission**, FLIRT Manager + Go/Rust signatures (library code auto-named — deobfuscate/de-noise before reversing logic).
- **Pathfinder** (Shift-F9): find call paths between two waypoints — great for "how does input reach the win gate".
- **IDB format changed** — 9.x IDBs don't open in 8.4; API was revised 8.x→9.x (see §5).

---

## 2. The MCP tool map (mrexodia/ida-pro-mcp — the canonical one)

Actual tool names. Reach for them in this rough order of leverage.

**Triage / survey**
- `survey_binary` — one-shot: metadata, segments, strings, imports, interesting funcs. **Start here** (the MCP equivalent of `triage.sh`/`recon.sh`).
- `server_health`, `server_warmup` — confirm bridge / prime caches.
- `list_funcs`, `func_query`, `list_globals`, `entity_query`, `imports`, `imports_query`.

**Read the code**
- `decompile` — pseudocode for a function. **Primary tool.** Prefer over `disasm`.
- `disasm` — raw asm when the decompiler lies or for exact bytes/gadgets.
- `func_profile`, `analyze_function` — compacted deep-dive on one function (cheaper than full decompile of a giant func).
- `basic_blocks`, `callgraph`, `callees` — control-flow / who-calls-what.

**Follow the flow**
- `xrefs_to`, `xref_query`, `xrefs_to_field` — who references this func/global/struct field. This is how you trace a global object array or a win-flag variable.
- `trace_data_flow` — follow a value.
- `find`, `find_regex`, `find_bytes`, `search_text`, `insn_query` — hunt constants, format strings, syscall stubs, magic values.

**Read data**
- `get_bytes`, `get_int`, `get_string`, `get_global_value`, `read_struct` — pull the embedded flag/key/table bytes directly.
- `int_convert` — **use this for base conversions instead of doing them myself** (avoids arithmetic mistakes).

**Build understanding (write into the IDB)**
- `rename` — name funcs/vars as I learn. Each rename makes the next decompile clearer.
- `set_comments`, `append_comments`, `add_bookmark` — annotate the gate, the bug, field offsets.
- `set_type`, `infer_types`, `type_apply_batch`, `declare_type`, `enum_upsert`, `read_struct`, `search_structs`, `type_query`, `type_inspect` — recover and apply structs so pseudocode shows `obj->content` not `*(a1+0x18)`.
- `stack_frame`, `declare_stack` — name stack locals (overflow offsets, buffer sizes).
- `set_op_type`, `make_data`, `define_func`, `define_code`, `undefine`, `force_recompile`, `patch_asm`, `patch`, `put_int` — fix bad analysis, patch to force a branch.
- `diff_before_after` — preview what a retype/rename does before committing.

**Scripting escape hatch**
- `py_eval`, `py_exec_file` — run IDAPython in-session (gated `@unsafe`). Use for anything the fixed tools don't cover (walk ctree, dump a jump table, batch-decode). See §5 for the API.

**Debugger** (extension, hidden by default — enable with `?ext=dbg` on the endpoint; only in interactive/attached contexts, not pure static idalib)
- `dbg_start`, `dbg_status`, `dbg_exit`, `dbg_continue`, `dbg_run_to`, `dbg_step_into`, `dbg_step_over`
- `dbg_add_bp`, `dbg_delete_bp`, `dbg_toggle_bp`, `dbg_bps`, `dbg_set_bp_condition`
- `dbg_regs`/`dbg_gpregs`/`dbg_regs_named` (+ `_remote`/`_all`), `dbg_stacktrace`, `dbg_read`, `dbg_write`

**Session mgmt (idalib backend)** — `idb_open`, `idb_list`, `idb_save`. Sessions are keyed by **session ID, not filename**; every call needs the ID. Workers self-exit after ~1h idle.

---

## 3. The loop (MCP-driven reversing)

```
survey_binary                 → arch, protections, strings, imports, win-condition candidates
  ↓ classify the flag/bug (STORED/CHECKED/COMPUTED for rev; BUG+PRIMITIVE for pwn)
list_funcs / func_query       → find main + handlers (rename them immediately)
decompile main                → read the menu/dispatch; note each handler
xrefs_to <global array>       → find the object struct; read the add-handler stores
  ↓ recover struct → declare_type + set_type → force_recompile
decompile <handler>           → now pseudocode shows named fields; spot the bug/gate
get_string / read_struct      → pull embedded flag/key bytes if STORED
  ↓ annotate: set_comments on the bug, the gate constant, the offsets
dbg_* (if attached)           → confirm the struct/overflow live
```

Rename + retype **every pass** — the decompiler re-runs on cleaner state and the third read is worth ten of the first. Bank offsets/constants named at the top of the solve, per [reversing.md](reversing.md).

---

## 4. Gotchas (MCP-specific)

1. **Token cost of `decompile` on a huge function.** A 3000-line `main` blows context. Use `func_profile`/`analyze_function` for a compacted view, or `disasm` a range, before a full `decompile`. Pagination default 1000 items, hard max 10000.
2. **Don't trust hallucinated arithmetic.** Use `int_convert` for hex/dec/base, `read_struct`/`get_int` for field values. The model is bad at this; the tool is exact.
3. **GUI plugin path is deprecated** in favor of `idalib-mcp` (headless). If the user is on the old in-IDA HTTP plugin (`127.0.0.1:13337/mcp` or `:8744/sse`), the GUI must be open with a DB loaded; the headless path doesn't need that.
4. **Debugger tools are gated** (`?ext=dbg`) and only work when a process is attached — not in static idalib. Don't reach for `dbg_*` on a Mach-O-on-Linux target; emulate instead (rev-ctf `emulation.md`).
5. **Library/obfuscated code:** FLIRT/Lumina auto-name libc-style funcs — don't reverse those, they're noise. But LLM-driven RE is poor at string-encryption / import-hashing / CFG-flattening; **deobfuscate first**, then decompile.
6. **Session is stateful** (idalib): calls need the session ID, not a path. If a call "can't find the DB", re-check the ID from `idb_list`.
7. **Decompiler still lies** on heavy optimization / hand-asm — cross-check `disasm` when pseudocode has phantom vars or wrong signedness (signed-index OOB bugs hide exactly here).

---

## 5. IDAPython 9.x (for `py_eval`/`py_exec_file`)

API was revised 8.x→9.x — prefer low-level `ida_*` modules over the `idc` shim. Key calls for a solve:

```python
# decompile programmatically
import ida_hexrays
cf = ida_hexrays.decompile(ea); print(str(cf))   # cf.body is the ctree (cinsn_t)

# iterate funcs / names
import idautils, idc
for ea in idautils.Functions(): print(hex(ea), idc.get_func_name(ea))

# xrefs
for x in idautils.XrefsTo(ea): print(hex(x.frm))

# bytes / strings / patch
import ida_bytes
ida_bytes.get_byte(ea); ida_bytes.get_strlit_contents(ea, -1, 0); ida_bytes.patch_byte(ea, v)
idc.get_wide_dword(ea)

# rename / demangle
import ida_name
ida_name.set_name(ea, "check_flag", ida_name.SN_CHECK); ida_name.demangle_name(s, 0)
```

Walk the **ctree** (`ctree_visitor_t`) to pattern-match flag checks and pull constants out of a comparison — faster than eyeballing a 200-line gate. Microcode (`mba_t`/`minsn_t`) is the IR that deobfuscation plugins (D-810, gooMBA) target for MBA/flattening.

**Headless outside MCP:** `idat -A -Sscript.py -Llog.txt ./chall`, or `idapro.open_database(path)` → use `ida_*` → `idapro.close_database()`. The newer **IDA Domain API** (v0.5.0, 9.4) is a cleaner higher-level wrapper (functions/types/xrefs + microcode/pseudocode) if hand-rolling a batch analyzer.

---

## 6. Sources

- IDA 9.4 release — https://hex-rays.com/blog/ida-9.4-release-a-new-dyld-shared-cache-swift-analysis-new-teams-add-on-and-more- · notes https://docs.hex-rays.com/release-notes/9_4 · arch/platform https://hex-rays.com/blog/ida-9.4-wider-processor-and-platform-support
- idalib headless — https://hex-rays.com/blog/4-powerful-applications-of-idalib-headless-ida-in-action
- IDAPython API — https://python.docs.hex-rays.com/ · ida_hexrays https://python.docs.hex-rays.com/ida_hexrays/index.html
- ida-pro-mcp (tool names from source) — https://github.com/mrexodia/ida-pro-mcp · https://deepwiki.com/mrexodia/ida-pro-mcp
- ida-mcp 2.0 (headless, ~190 tools) — https://jtsylve.blog/post/2026/03/25/Announcing-ida-mcp-2
