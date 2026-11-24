---
name: docker-debug-setup
description: Create debug-ready Dockerfile variants for authorized CTF challenge containers. Use for web-ctf, rev-ctf, and pwn-ctf folders when the user wants Codex to modify or generate Dockerfile.debug files that add debugging tools such as gdb, gdbserver, strace, ltrace, procps, curl, netcat, Node/Python debug conveniences, and run notes while the user manually builds the image and provides the image name.
---

# Docker Debug Setup

Prepare a local challenge container for easier debugging, then let the user build it manually.

## Contract

- Create `Dockerfile.debug` next to the original Dockerfile.
- Preserve the original Dockerfile.
- Add debug packages and environment switches only for local CTF/lab debugging.
- Do not run `docker build` unless the user explicitly asks. The normal handoff is: tell the user to run `docker build -f Dockerfile.debug -t <challenge_name> .`, then wait for the image name.
- Do not bake secrets, flags, private keys, solved payloads, or challenge answers into the debug image.

## Choose Kind

- `web`: add shell, curl/wget, procps, netcat, DNS tools, jq, editor, Python. For Node apps, expose/use `NODE_OPTIONS='--inspect=0.0.0.0:9229'` when useful.
- `pwn`: add `gdb`, `gdbserver`, `strace`, `ltrace`, `file`, `binutils`, `patchelf`, `checksec`, Python/pip, and netcat. Debug runs usually need `--cap-add=SYS_PTRACE --security-opt seccomp=unconfined`.
- `rev`: add `gdb`, `strace`, `ltrace`, `file`, `binutils`, `radare2` when available, Python, `xxd`, and process tools.

## Workflow

1. Read the original Dockerfile and identify base family: Alpine, Debian/Ubuntu, or other.
2. Generate `Dockerfile.debug` by inserting debug package installation after the final `FROM` stage.
3. If multi-stage, modify only the final runnable stage unless the user asks to debug the builder.
4. Write `docker-debug-run-notes.txt` with build/run commands.
5. Ask the user to build manually and give the resulting image name.

## Helper

Use `scripts/docker_debug_setup.py`:

```bash
python scripts/docker_debug_setup.py /path/to/challenge --kind web --app-port 1337
python scripts/docker_debug_setup.py /path/to/challenge --kind pwn --app-port 1337
python scripts/docker_debug_setup.py /path/to/challenge --kind rev
```

Review `Dockerfile.debug` before handoff.
