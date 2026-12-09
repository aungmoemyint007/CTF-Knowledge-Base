# CERT UP — Outback Overflow 2026

- OSINT / Easy / 100 points; author digitalsurf.
- Source: user-supplied write-up; authorized CTF practice; publication restrictions unknown.
- Evidence status: reported observations, not independently checked. Platform acceptance unknown.

## Method
The title suggests TLS certificates; transparency suggests CT logs; peace suggests a hostname keyword. Search the supplied organizer domain at https://crt.sh/ using hscyber.org or %.hscyber.org. Inspect certificate subject, SAN, issuer and validity. Reported hostname: i-am-at-p3ace.hscyber.org. Reported certificate records: https://crt.sh/?id=29754886660 and https://crt.sh/?id=30092416498. First record reportedly issued by ZeroSSL RSA DV SSL CA 2, valid 2026-10-06 to 2027-01-04.

## Reproduction commands (not executed here)
```bash
curl -fsSG 'https://crt.sh/' --data-urlencode 'q=%.hscyber.org' --data-urlencode 'output=json' | jq -r '.[].name_value' | sort -u
nslookup i-am-at-p3ace.hscyber.org 8.8.8.8
nslookup i-am-at-p3ace.hscyber.org 1.1.1.1
```
Requires curl, jq and nslookup; DNS commands also work in Windows PowerShell. Both resolvers reportedly returned NXDOMAIN. No original evidence exports supplied.

## Candidate and limitations
`OO{i-am-at-p3ace}` is inferred from the hostname and challenge wording; not a verified flag. Preserve case and punctuation. CT records show certificate logging, not proof of historical DNS resolution, current service availability or ownership. NXDOMAIN is a time-specific observation. Duplicate certificates may refer to the same hostname; deduplicate SAN values. Do not mistake a thematic match for acceptance. Verify certificate records independently and submit only within authorized competition rules.

## Reusable detection pattern
Certificate/title hint + transparency keyword -> CT search -> SAN/CN extraction -> deduplication -> clue matching -> DNS cross-check -> candidate validation. Passive public-source research first; no active service probing required. Record certificate IDs, retrieval dates and resolver results. No confirmed failed flag submission reported.
