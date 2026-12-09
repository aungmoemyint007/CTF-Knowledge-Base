# TUCTF 2026 — Ordering
Category: Forensics / DNS exfiltration. Recovered from prior session notes; original PCAP and solver unavailable during this audit.

Reported method: isolate five DNS A-query labels under ordering.com, sort by timestamp rather than capture listing order (reported index order 1,2,5,3,4), concatenate the hex fragments, decode hex, and re-encode to check exact reconstruction. Prior notes report a flag-format result and round-trip consistency, but no confirmed platform acceptance. Exact payload not recovered in this audit.

Reproduction plan: hash the capture, inspect Wireshark DNS queries or run `tshark -r dns_stuff.pcap -Y 'dns.flags.response == 0 && dns.qry.type == 1' -T fields -e frame.time_epoch -e dns.qry.name`; filter to the challenge suffix, inspect duplicates and sort numeric timestamps. Validate fragment boundaries, hex alphabet and even length before decoding. Timestamp order and DNS label contents must be verified on the original. No commands run on the original here.

Reusable detection pattern: unusually encoded subdomain labels, repeated suffix, ordering clues; ordinary DNS telemetry may resemble exfiltration. Preserve exact query spelling, case and ordering; do not claim flag acceptance from format alone.
