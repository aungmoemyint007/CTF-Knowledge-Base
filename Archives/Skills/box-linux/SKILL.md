---
name: box-linux
description: Perform Linux foothold and privilege-escalation work in authorized box-machine CTFs. Use after gaining a shell, file read, command execution, or credentials on a Linux target. Covers shell stabilization, local enumeration, credential hunting, sudo/SUID/capabilities/cron/services/path abuse, containers, lateral movement clues, and proof collection.
---

# Box Linux

Turn a Linux foothold into user and root proof without losing track of evidence.

## Foothold Hygiene

- Record whoami, hostname, IPs, cwd, shell type, and how access was obtained.
- Stabilize only as needed for the task. Avoid persistence.
- Do not overwrite system files unless the exploit path requires it and the lab can reset.
- Save command output that proves access and impact.

## Enumeration Order

1. Identity and groups: `id`, `sudo -l`, shell, home, history if readable.
2. Filesystem clues: web roots, app configs, backups, databases, SSH keys, writable paths.
3. Process and service clues: listening ports, cron, systemd timers, service users.
4. Privilege vectors: sudo rules, SUID/SGID, file capabilities, PATH hijack, writable scripts, wildcard injection.
5. Kernel/container context: namespaces, Docker/LXC, mounts, NFS, unusual capabilities.
6. Lateral movement: reused creds, SSH keys, database creds, internal services.

## Container And Shared Datastore Bias

- When the first shell is inside Docker, immediately check mounted paths such as `/datastore`, `/data`, `/mnt`, `/shared`, and app upload directories.
- If a host-side service consumes a container-writable mount, use the mount as the pivot. This can beat reverse shells or Ligolo setup.
- On Bedside-style chains, `datawrangler` can plant `/datastore/checkpoints/latest.pt` and a minimal `/datastore/processed/valid.png`, then the host `developer` user can trigger a sudo MONAI trainer that loads the checkpoint.

## Validation

For each escalation candidate, write:

```text
vector:
requirement:
evidence:
exploit command:
expected result:
rollback or reset note:
```

Use `exploit-validator` before relying on an escalation. Use `artifact-analyst` for local files, databases, archives, or binaries. Use `pwn-ctf` if escalation becomes binary exploitation.
