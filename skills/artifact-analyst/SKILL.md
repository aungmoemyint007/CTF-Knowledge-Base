---
name: artifact-analyst
description: Analyze artifacts recovered from authorized CTF boxes and labs. Use for downloaded configs, source trees, archives, backups, databases, logs, memory strings, binaries, scripts, certificates, keys, tickets, pcaps, images, documents, and credential material. Produces extracted facts, secrets, attack paths, and next actions.
---

# Artifact Analyst

Treat every file as evidence first and an exploit path second.

## Workflow

1. Preserve original path, source host, owner, permissions, and hash when useful.
2. Identify type with file magic before parsing.
3. Extract safely into a work directory, not over the original.
4. Search for secrets, endpoints, paths, versions, users, tokens, and disabled checks.
5. Parse structured data with structured tools when available.
6. Hand off findings to the relevant role skill.

## Common Artifacts

- Source/config: env files, DB strings, API keys, debug flags, JWT secrets.
- Archives/backups: hidden files, old source, deployment scripts, password reuse.
- Databases: users, hashes, reset tokens, roles, hidden records.
- PCAPs/logs: credentials, cookies, internal hosts, commands, upload paths.
- Binaries/scripts: hardcoded secrets, unsafe sudo paths, custom crypto, command injection.
- Certificates/keys/tickets: domains, principals, Kerberos/SSH pivots.
- ML artifacts: PyTorch checkpoints, MONAI training inputs, pickles, model weights. Treat `torch.load()` on attacker-controlled files as code execution.

## ML/Pickle Artifacts

- A `.pt`, `.pth`, `.pkl`, `.pickle`, or checkpoint file may execute code when loaded by Python tooling.
- If a privileged process runs `torch.load`, `pickle.load`, `joblib.load`, or similar against a writable shared directory, build a minimal payload artifact and validate it with a harmless proof first.
- For PyTorch checkpoint privesc, match the expected checkpoint shape when known, then include a payload object whose `__reduce__` executes the command. Bedside's trainer accepted a dict-like checkpoint under `/datastore/checkpoints/latest.pt`.
- If the app expects processed input files, plant both the checkpoint and a minimal valid sample file so the trainer reaches the load path.

## Output Shape

```text
artifact:
type:
origin:
facts:
secrets:
attack_paths:
next_action:
```

Use `rev-ctf`, `crypto-ctf`, or `pwn-ctf` when an artifact becomes a classic reversing, crypto, or exploitation challenge.
