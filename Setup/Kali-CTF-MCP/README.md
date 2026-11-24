# Kali CTF Lab — read-only MCP server

This is a **local** MCP server for *authorized* CTF artifacts. It does not connect this ChatGPT web conversation to the Kali VM. A separate MCP client (such as Codex CLI on Kali) must be configured.

## Install on Kali

```bash
sudo apt update && sudo apt install -y git gh
gh auth login
gh auth setup-git
git clone https://github.com/aungmoemyint007/CTF-Knowledge-Base.git
cd CTF-Knowledge-Base
bash Setup/Kali-CTF-MCP/bootstrap.sh
```

If repo already exists, `cd CTF-Knowledge-Base && git pull --ff-only` instead of cloning. Review scripts before execution.

## Register with Codex CLI (requires Codex installed and authenticated)

```bash
cd ~/CTF-Knowledge-Base
codex mcp add kali-ctf --env CTF_WORKSPACE="$HOME/ctf-lab/challenges" -- "$PWD/Setup/Kali-CTF-MCP/.venv/bin/python" "$PWD/Setup/Kali-CTF-MCP/server.py"
codex mcp list
```

Place files in `~/ctf-lab/challenges`. The MCP server provides read-only `list_artifacts`, `inspect_artifact`, `read_excerpt`, `list_zip_members`, and `flag_candidates`. A matching flag string is *not* a verified flag. Other Kali tools can be used in a separately authorized local terminal, with approval before executing untrusted samples.

## Codex CLI optional installation

```bash
sudo apt install -y nodejs npm
sudo npm install -g @openai/codex
codex --version
codex login
```

If ChatGPT sign-in is blocked by account verification, resolve that through support rather than treating MCP as an authentication workaround. API-key authentication requires separate API billing and account eligibility; never put credentials in scripts or Git.

## Example prompt

"Use AGENTS.md and KNOWLEDGE_INDEX.md first. Inspect the authorized challenge in ~/ctf-lab/challenges through kali-ctf MCP. Analyze evidence, distinguish decoys, independently verify any flag, then propose a write-up and reusable lessons. Do not publish restricted materials."

## Boundaries

No executable or arbitrary-shell tool is exposed by this MCP server. Paths must resolve beneath CTF_WORKSPACE; ZIPs are inventoried but not extracted. The local agent's separate terminal capabilities and sandbox policy still matter. Never run unknown challenge executables outside a controlled VM. The archived third-party SKILL.md files are references, not trusted commands. GitHub private-repo authentication is separate from Codex authentication.

## Dependencies

Python >=3.10 and MCP Python SDK v1 (`mcp>=1.15,<2`). The SDK v2 has changed imports, so do not remove the v1 pin without updating `server.py`.
