---
name: box-windows-ad
description: Enumerate and exploit Windows and Active Directory services in authorized box-machine CTF labs. Use for SMB, RPC, LDAP, Kerberos, WinRM, MSSQL, RDP, AD CS, BloodHound-style reasoning, password spraying within scope, kerberoasting/asreproasting, share loot, privilege escalation, lateral movement, and domain proof.
---

# Box Windows/AD

Model identity, privileges, and reachable services before attacking.

## Start With Scope

- Confirm target IPs, domain names, allowed credential use, and rate limits.
- Avoid password spraying unless the lab scope permits it.
- Store raw outputs from NetExec, smbclient, ldapsearch, and related tools.

## Enumeration Order

1. Host and domain: hostname, domain, DCs, time skew, SMB signing, OS build.
2. Anonymous access: shares, RPC users/groups, LDAP bind behavior.
3. Credentials: validate once, then enumerate with that identity.
4. Shares and files: configs, scripts, backups, KeePass, web configs, unattend files.
5. Kerberos: AS-REP roast, Kerberoast, SPNs, delegation, clock skew.
6. Privilege graph: local admin, group membership, ACL edges, GPO, AD CS, sessions.
7. Execution paths: WinRM, SMB service creation, scheduled tasks, MSSQL xp_cmdshell, web shells.

## Evidence Format

```text
identity:
access:
host:
proof:
next_edge:
confidence:
```

Use `artifact-analyst` for downloaded loot. Use `exploit-validator` before declaring an AD path exploitable.
