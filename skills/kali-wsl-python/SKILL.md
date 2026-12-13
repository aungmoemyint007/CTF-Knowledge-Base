---
name: kali-wsl-python
description: Work in the user's Kali Linux WSL distro as gh0st69 with the Python virtual environment active. Use for Linux commands, CTF/lab work, Python, packages, sudo, scripts, and shell debugging. Treat WSL bash as the real working shell and use Windows only as the wsl.exe transport. Target distro is `kali-linux`; venv is `/home/gh0st69/.venv`; challenge helpers live in `/home/gh0st69/.codex/challenge-env`.
---

# Kali WSL Python

## Defaults

- Target WSL distro: `kali-linux`
- Target WSL user: `gh0st69`
- Default WSL home: `/home/gh0st69`
- Preferred Python: `/home/gh0st69/.venv/bin/python`
- Challenge workspace: `/home/gh0st69/codex-challenges`
- Challenge helper env: `/home/gh0st69/.codex/challenge-env`
- Challenge shell launcher: `/home/gh0st69/.codex/bin/codex-challenge-shell`
- Windows PowerShell is transport only. Run the actual work in a login-like WSL bash as `gh0st69`, from home, with the venv active. Prefer single quotes around the Bash payload so PowerShell does not expand Bash variables, command substitutions, or escape sequences before WSL receives them:

```powershell
wsl.exe --distribution kali-linux --user gh0st69 --exec bash -lc 'cd /home/gh0st69 && source /home/gh0st69/.venv/bin/activate && <command>'
```

- Preferred Python command shape (use `python`, `pip`, and tools from the active venv):

```powershell
wsl.exe --distribution kali-linux --user gh0st69 --exec bash -lc 'cd /home/gh0st69 && source /home/gh0st69/.venv/bin/activate && python <script>'
```

- Complex payload rule: do not put exploit payloads inline when they contain quotes, braces, `$`, backticks, command substitutions, shell metacharacters, URL-encoded blobs, SQL, JSON, SSTI, or command-injection strings. Put them in a Python script, a payload file, or stdin, and keep the `wsl.exe` command boring:

```powershell
wsl.exe --distribution kali-linux --user gh0st69 --exec bash -lc 'cd /home/gh0st69 && source /home/gh0st69/.venv/bin/activate && python /mnt/c/path/to/solve.py'
```

Use inline `curl` only for simple probes whose data does not require nested quoting. If a command fails with a quote/brace parse error, stop rebuilding the one-liner and move the payload into Python or a file.

The user's visible prompt is fish-like, but prompt cosmetics are not required for execution. Preserve the semantic state: `gh0st69`, `~`, and `(.venv)`.

## Workflow

1. Use this skill whenever the work belongs inside Kali WSL instead of Windows.
2. Always dispatch Linux work through `wsl.exe --distribution kali-linux --user gh0st69 --exec bash -lc ...`; do not silently run equivalent commands in Windows PowerShell.
3. Begin each independent command with `cd /home/gh0st69 && source /home/gh0st69/.venv/bin/activate`; use `python`, `pip`, `which`, and installed tools from that environment.
4. Keep multi-step work in one WSL command or one persistent WSL terminal so cwd, exports, and venv state survive between steps.
5. Quote paths carefully across Windows and Linux boundaries. Keep only the transport wrapper in PowerShell and all logic in Bash. Use single-quoted Bash payloads from PowerShell by default; use double quotes only for simple commands with no `$`, `$(...)`, backticks, or backslash-sensitive text. For exploit payloads, prefer scripts/files/stdin over shell quoting.
6. When a command needs repo files from the Windows workspace, translate paths before running in WSL, for example:

```powershell
wsl.exe --distribution kali-linux --user gh0st69 --exec wslpath -a "C:\Users\gh0st69\Documents\Codex\2026-07-19\hi"
```

7. For multi-step WSL tasks, first verify identity, home, cwd, and Python:

```powershell
wsl.exe --distribution kali-linux --user gh0st69 --exec bash -lc 'cd /home/gh0st69 && source /home/gh0st69/.venv/bin/activate && whoami && echo "$HOME" && pwd && command -v python && python --version && uname -srm'
```

If a WSL call reports `Wsl/Service/E_ACCESSDENIED`, immediately retry a minimal direct exec before diagnosing WSL itself:

```powershell
wsl.exe --distribution kali-linux --user gh0st69 --exec /bin/echo hello-from-kali
```

If the direct exec works, treat the previous failure as a host-shell quoting problem and rebuild the command with a single-quoted Bash payload.

## Challenge Shell

Use the challenge helpers inside the same WSL shell for CTF/lab work, quick Python experiments, and repeated command sessions:

```powershell
wsl.exe --distribution kali-linux --user gh0st69 --exec bash -lc 'cd /home/gh0st69 && source /home/gh0st69/.venv/bin/activate && source /home/gh0st69/.codex/challenge-env && cxinfo'
```

Launch an interactive challenge shell when the terminal is visible to the user:

```powershell
wsl.exe --distribution kali-linux --user gh0st69 --exec /home/gh0st69/.codex/bin/codex-challenge-shell
```

Available helper functions after sourcing `/home/gh0st69/.codex/challenge-env`:

- `cxinfo`: print user, home, challenge workspace, and Python version.
- `cxcd`: cd to `/home/gh0st69/codex-challenges`.
- `cxmk <name>`: create and cd into a challenge folder.
- `cxpy ...`: run `/home/gh0st69/.venv/bin/python`.
- `cxpip ...`: run pip through the venv Python.
- `cxsudo ...`: run sudo using `CODEX_SUDO_PASSWORD` from the current shell environment.

Do not store sudo passwords in files. If sudo is needed, pass the password only for that command or set `CODEX_SUDO_PASSWORD` only in the current shell process.
