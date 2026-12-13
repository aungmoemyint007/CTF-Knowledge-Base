# Quiet shell win paths

Some hidden win helpers do not produce a prompt, banner, or any obvious post-trigger output. That does **not** mean the exploit failed.

## Rule

After any callback overwrite, hidden helper jump, or suspected `execve("/bin/sh", ...)` path, immediately send an active command:

- `id`
- `echo PWNED`
- `pwd`
- `cat flag.txt`

Do not wait for a prompt before testing liveness.

## Zigzag lesson (2026-08-10)

- The heap corruption and callback overwrite were already enough.
- The hidden helper at `pie_base + 0x6b820` spawned `/bin/sh`.
- The shell was quiet on the hosted service, so lack of a prompt looked like failure.
- That false negative sent the solve down unnecessary arbitrary-read, ORW, and stack-return paths.

## Reusable takeaway

When a shell path seems plausible but silent, verify with a command before discarding it. A quiet shell is still a shell.
