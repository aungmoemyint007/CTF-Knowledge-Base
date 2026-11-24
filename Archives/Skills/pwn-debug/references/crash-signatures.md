# Crash signatures

Use the smallest probe that can distinguish the likely causes.

| Symptom | First confirming probe | Common cause |
|---|---|---|
| `SIGSEGV` at `ret` | Inspect `$rsp`, saved RIP, and cyclic offset | wrong overwrite length, stack pivot, bad alignment |
| crash inside `system`/libc SSE | Check `$rsp % 16` at call | missing alignment `ret` gadget |
| `unaligned tcache chunk detected` | Decode the poisoned `fd`; check target modulo 16 | unaligned target or wrong safe-linking key |
| `double free detected in tcache` | Inspect tcache key and operation sequence | same live chunk freed twice without bypass |
| `corrupted size vs. prev_size` | Inspect adjacent headers before `free` | overflow/off-by-null broke consolidation metadata |
| exploit blocks on input | Break on `read`/`recv`; inspect requested length and pending bytes | `sendline` used for fixed raw read, short send, prompt mismatch |
| leak changes wildly | Print raw bytes and parse length before unpacking | truncated delimiter, newline loss, signed/width error |
| local works, remote fails | Verify libc/ld hashes and recompute bases from the raw leak | wrong runtime, hidden environment-dependent stack delta |
| crash occurs after several good stages | Break at the first write to the corrupted address | late symptom of an earlier overwrite |

For heap failures, break on `__libc_message`, `malloc_printerr`, `malloc`, and `free`. For I/O drift, enable pwntools debug logging only around the smallest failing transaction.
