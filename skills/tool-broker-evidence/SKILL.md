---
name: tool-broker-evidence
description: Apply a tool-broker discipline for authorized CTF and box-machine work. Use before running Nmap, httpx, ffuf, Nuclei, curl, NetExec, smbclient, ldapsearch, enum4linux-ng, custom parsers, or other security tools. Validates arguments, avoids arbitrary shell sprawl, applies timeouts and rate limits, resolves secrets safely, and stores raw evidence.
---

# Tool Broker Evidence

Run tools as typed actions with evidence capture.

## Broker Rules

- Accept only tools needed for the current hypothesis.
- Validate target, port, protocol, wordlist, rate, timeout, and output path.
- Avoid arbitrary shell pipelines when a direct tool invocation is clearer.
- Use timeouts and rate limits, especially against web fuzzing and auth endpoints.
- Store raw output before parsing.
- Keep secrets in environment/session memory, not in skill files.

## Registered Tool Styles

```text
scan_tcp(target, ports, rate, output)
probe_http(url, method, headers, body, output)
fuzz_path(base_url, wordlist, extensions, rate, output)
fuzz_vhost(target, host_header, wordlist, rate, output)
probe_smb(target, credential, output)
probe_ldap(target, credential, base_dn, output)
validate_exploit(target, preconditions, command_or_request, output)
parse_artifact(path, parser, output)
wait_for_callback(name, timeout, output)
plant_artifact(path, content_type, trigger, output)
```

## Evidence Pipeline

```text
raw output -> parser -> normalized evidence -> deduplication -> fact extraction -> hypothesis update -> next action
```

For worker-driven exploits, capture both the upload/write response and the delayed worker evidence. Use timeout values that match the application hint or observed poll cadence instead of declaring failure immediately.

## Refusal Conditions

- Target is outside stated scope.
- User requests stealth, persistence, evasion, malware, or destructive action outside a lab.
- Tool action would spray, brute force, or exploit broadly without explicit CTF/lab scope.

When blocked, explain the scope issue and suggest a safe lab-style alternative.
