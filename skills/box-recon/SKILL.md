---
name: box-recon
description: Perform authorized recon for box-machine CTF targets. Use for IP or hostname enumeration, nmap/httpx/ffuf/nuclei/curl service discovery, DNS and vhost discovery, SMB/LDAP/RPC basics, version fingerprinting, attack-surface notes, and turning raw tool output into normalized evidence for a machine solve.
---

# Box Recon

Build a reliable map of the target before committing to an exploit path.

## Rules

- Confirm scope and target first.
- Use `tool-broker-evidence` for tool-heavy commands.
- Save raw output, then extract normalized facts.
- Run broad discovery first, then focused probes.
- Avoid noisy brute force until the surface suggests it.

## Workflow

1. Create a workspace with `raw/`, `notes/`, and `scripts/` if none exists.
2. Identify host availability and clock/network quirks.
3. Run full TCP discovery, then service/version probes.
4. For web ports, enumerate title, tech, routes, vhosts, methods, source leaks, and interesting parameters.
5. For SMB/RPC/LDAP, enumerate anonymous access, shares, domain naming, users, policies, and signing.
6. For unusual services, capture banners and search local knowledge before guessing.
7. Produce a prioritized attack surface list.

## Normalized Evidence

Record facts in this shape:

```text
host: <ip-or-name>
port: <port/proto>
service: <name/version/confidence>
evidence: <raw file path or exact output>
hypothesis: <possible attack path>
next: <focused validation action>
```

## Tool Hints

- `nmap`: full TCP, then targeted scripts for discovered ports.
- `httpx` or `curl`: titles, status, headers, redirects, TLS names.
- `ffuf`: vhosts, directories, backups, extensions.
- `nuclei`: use as a hint generator, then validate manually.
- `smbclient`, `rpcclient`, `enum4linux-ng`, `ldapsearch`, `netexec`: Windows and AD discovery.

Hand off to `box-web-api`, `box-linux`, `box-windows-ad`, or `artifact-analyst` when a concrete path appears.
