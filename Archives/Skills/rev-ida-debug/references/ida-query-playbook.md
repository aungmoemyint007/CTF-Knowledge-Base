# IDA MCP query playbook

Tool names vary by MCP server. Discover capabilities and map them to these operations.

| Need | Capability to find | Expected evidence |
|---|---|---|
| Confirm connection | health/status/session list | active database and analysis state |
| Survey target | binary summary, segments, imports, strings, functions | format, arch, anchors |
| Read logic | decompile/function analysis | pseudocode for one bounded function |
| Resolve ambiguity | disassemble/basic blocks | exact instructions and branches |
| Follow input/flag | xrefs, callers/callees, data flow | path into the decisive gate |
| Recover data | bytes/string/integer/global readers | exact constants and blobs |
| Improve pseudocode | rename, set type, declare struct/enum, stack variables | stable semantic model |
| Preserve findings | comments, bookmarks, save database | reusable annotated IDB |
| Prove dynamically | debugger start/break/step/register/memory tools | runtime state at the gate |

## Query order for easy challenges

1. Search success, failure, flag-format, password, and input-prompt strings.
2. Follow xrefs to the most distinctive string.
3. Decompile its containing function and immediate caller.
4. Find the compare or transform controlling the success edge.
5. Extract constants/arrays directly.
6. Reimplement the condition outside IDA and verify it.

## Query order for stripped or larger targets

1. Locate entry point and main through startup calls or runtime metadata.
2. Identify input and output imports, then enumerate their callers.
3. Rename the dispatcher and handlers as their behavior becomes proven.
4. Trace controlled data forward and the success path backward.
5. Recover types only around the meeting point.
6. Validate suspicious decompiler expressions with raw assembly.

Never dump every function into context. Narrow by strings, imports, xrefs, and call paths first.
